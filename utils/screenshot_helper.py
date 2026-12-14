import hashlib
import re
from pathlib import Path
from datetime import datetime
from playwright.sync_api import Page, BrowserContext
from utils.logger import log


_MAX_NAME = 120


def _safe_name(node_id: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", node_id)
    if len(name) <= _MAX_NAME:
        return name
    digest = hashlib.sha256(node_id.encode()).hexdigest()[:8]
    return f"{name[:_MAX_NAME - 9]}_{digest}"


def capture_screenshot(page: Page, node_id: str) -> str:
    dest = Path("reports/screenshots")
    dest.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = dest / f"{_safe_name(node_id)}_{ts}.png"
    page.screenshot(path=str(path), full_page=True)
    log.info(f"Screenshot → {path}")
    return str(path)


def capture_trace(context: BrowserContext, node_id: str) -> str:
    dest = Path("reports/traces")
    dest.mkdir(parents=True, exist_ok=True)
    path = dest / f"{_safe_name(node_id)}.zip"
    context.tracing.stop(path=str(path))
    log.info(f"Trace → {path}")
    return str(path)
