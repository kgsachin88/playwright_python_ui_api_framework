import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from utils.logger import log

ROOT = Path(__file__).parents[2]
CONFIG_VARS = (
    "ENV", "BASE_URL", "API_BASE_URL", "API_KEY", "BROWSER", "HEADLESS",
    "TIMEOUT", "APP_USERNAME", "PASSWORD", "SLOW_MO",
)


class _StubApi(BaseHTTPRequestHandler):
    """Minimal local API so framework tests never depend on a public service."""

    def _reply(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _body(self) -> str:
        return self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()

    def do_GET(self):
        if self.path.startswith("/api/users"):
            self._reply(200, {"data": []})
        elif self.path == "/api/headers":
            self._reply(200, {k.lower(): v for k, v in self.headers.items()})
        else:
            self._reply(404, {})

    def do_POST(self):
        raw = self._body()
        if self.path == "/api/login":
            ok = json.loads(raw) == {"email": "qa", "password": 'p"w\\d'}
            self._reply(200 if ok else 401, {"token": "stub-token"} if ok else {})
        elif self.path.startswith("/api/"):
            self._reply(201, {"raw": raw})
        else:
            self._reply(404, {})

    def do_PUT(self):
        self._reply(200, {"raw": self._body()})

    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def stub_api_url():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _StubApi)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/api"
    server.shutdown()
    server.server_close()


@pytest.fixture
def log_text():
    """Callable returning everything logged so far in this test, DEBUG included."""
    messages = []
    sink = log.add(messages.append, level="DEBUG", format="{message}")
    yield lambda: "".join(messages)
    log.remove(sink)


@pytest.fixture
def clean_env(monkeypatch):
    for name in CONFIG_VARS:
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


@pytest.fixture
def run_python(tmp_path):
    """Run Python in an isolated folder with the framework importable."""

    def run(*args: str, **env: str) -> subprocess.CompletedProcess:
        base = {
            k: v for k, v in os.environ.items()
            if k not in CONFIG_VARS and not k.startswith("PYTEST_")
        }
        return subprocess.run(
            [sys.executable, *args],
            cwd=tmp_path,
            env={**base, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8", **env},
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )

    return run


@pytest.fixture
def run_inner(tmp_path, run_python):
    """Run test source in a separate pytest process using the real conftest."""

    def run(source: str, *args: str, **env: str) -> subprocess.CompletedProcess:
        (tmp_path / "pytest.ini").write_text("[pytest]\n")
        (tmp_path / "conftest.py").write_text("from tests.conftest import *\n")
        (tmp_path / "test_inner.py").write_text(source)
        return run_python("-m", "pytest", "-p", "no:cacheprovider", *args, **env)

    return run
