# Playwright Python Automation Framework — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a reusable, industry-standard Playwright Python automation framework supporting UI (SPA/MPA) and API testing across multiple applications, with Allure/HTML reporting and GitHub Actions + Jenkins CI/CD.

**Architecture:** Layered architecture — a generic `core/`, `fixtures/`, `utils/`, `components/` layer forms the reusable engine. Each application under test lives in `apps/<app_name>/` with its own Page Objects and test data. Teams add a new app by dropping a folder into `apps/` without touching the core. pytest-playwright provides browser lifecycle management; our fixtures extend it via `browser_type_launch_args` and `browser_context_args` hooks.

**Tech Stack:** Python 3.12+, playwright, pytest, pytest-playwright, allure-pytest, pytest-html, pytest-xdist, python-dotenv, loguru, faker

---

## File Map

| File | Responsibility |
|---|---|
| `requirements.txt` | All pinned dependencies |
| `pytest.ini` | pytest config: paths, markers, default addopts |
| `.gitignore` | Excludes artifacts, venv, secrets |
| `config/config.py` | Loads `.env.<ENV>`, exposes typed `Config` dataclass |
| `config/.env.dev` | Dev environment defaults |
| `config/.env.staging` | Staging environment defaults |
| `config/.env.prod` | Prod environment defaults |
| `utils/logger.py` | Loguru setup, exports `log` singleton |
| `utils/screenshot_helper.py` | `capture_screenshot()`, `capture_trace()` on failure |
| `utils/data_generator.py` | Faker-backed `DataGenerator` class |
| `core/base_page.py` | `BasePage` abstract class — wraps every Playwright action |
| `core/base_api_client.py` | `BaseApiClient` — wraps `APIRequestContext` with logging |
| `components/navbar.py` | Reusable `Navbar` component (extends BasePage) |
| `components/modal.py` | Reusable `Modal` component (extends BasePage) |
| `components/data_table.py` | Reusable `DataTable` component (extends BasePage) |
| `fixtures/browser_fixtures.py` | `config`, `browser_type_launch_args`, `browser_context_args` fixtures |
| `fixtures/api_fixtures.py` | `api_context`, `auth_token` fixtures |
| `tests/conftest.py` | Root conftest: imports all fixtures, failure hook for screenshots/traces |
| `tests/unit/test_config.py` | Unit tests for Config loading |
| `tests/unit/test_data_generator.py` | Unit tests for DataGenerator |
| `apps/sample_app/pages/login_page.py` | LoginPage POM for saucedemo.com |
| `apps/sample_app/pages/home_page.py` | HomePage POM for saucedemo.com |
| `apps/sample_app/test_data/users.json` | Test user credentials |
| `tests/ui/sample_app/test_login.py` | UI smoke tests: login flows |
| `tests/api/sample_app/test_users_api.py` | API smoke tests against reqres.in |
| `.github/workflows/playwright-tests.yml` | GitHub Actions: matrix across browsers |
| `Jenkinsfile` | Jenkins declarative pipeline |
| `FRAMEWORK.md` | Full onboarding documentation |

---

## Task 1: Project Scaffold

**Files:**
- Create: `requirements.txt`
- Create: `pytest.ini`
- Create: `.gitignore`
- Create: `config/__init__.py`, `core/__init__.py`, `components/__init__.py`, `fixtures/__init__.py`, `utils/__init__.py`, `apps/__init__.py`, `apps/sample_app/__init__.py`, `apps/sample_app/pages/__init__.py`, `tests/__init__.py`, `tests/unit/__init__.py`, `tests/ui/__init__.py`, `tests/ui/sample_app/__init__.py`, `tests/api/__init__.py`, `tests/api/sample_app/__init__.py`
- Create: `reports/.gitkeep`, `allure-results/.gitkeep`, `logs/.gitkeep`

- [ ] **Step 1: Create `requirements.txt`**

```
# Browser automation
playwright>=1.49.0
pytest-playwright>=0.6.2

# Test runner
pytest>=8.3.0

# Reporting
allure-pytest>=2.13.5
pytest-html>=4.1.1

# Parallel execution
pytest-xdist>=3.6.0

# Configuration
python-dotenv>=1.0.1

# Logging
loguru>=0.7.2

# Test data
faker>=33.0.0

# HTTP client
requests>=2.32.3
```

- [ ] **Step 2: Create `pytest.ini`**

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --html=reports/report.html
    --self-contained-html
    --alluredir=allure-results
    --screenshot=only-on-failure
    --video=retain-on-failure
    --tracing=retain-on-failure
markers =
    ui: UI browser tests
    api: API tests (no browser)
    smoke: Smoke suite - critical happy paths
    regression: Full regression suite
```

- [ ] **Step 3: Create `.gitignore`**

```
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.eggs/
*.egg

# Virtual environment
venv/
.venv/
env/

# Test artifacts
allure-results/
reports/
logs/
playwright-report/
test-results/

# Secrets — keep .env.* structure files but exclude local overrides
.env.local

# IDE
.idea/
.vscode/
*.swp
.DS_Store
Thumbs.db
```

- [ ] **Step 4: Create all `__init__.py` files and placeholder dirs**

Run:
```bash
# Windows PowerShell
$dirs = @(
  "config","core","components","fixtures","utils",
  "apps","apps/sample_app","apps/sample_app/pages","apps/sample_app/test_data",
  "components","tests","tests/unit","tests/ui","tests/ui/sample_app",
  "tests/api","tests/api/sample_app","reports","allure-results","logs"
)
foreach ($d in $dirs) { New-Item -ItemType Directory -Force $d | Out-Null }
foreach ($d in @("config","core","components","fixtures","utils","apps","apps/sample_app","apps/sample_app/pages","tests","tests/unit","tests/ui","tests/ui/sample_app","tests/api","tests/api/sample_app")) {
  New-Item -ItemType File -Force "$d/__init__.py" | Out-Null
}
"" | Out-File -FilePath "reports/.gitkeep"
"" | Out-File -FilePath "allure-results/.gitkeep"
"" | Out-File -FilePath "logs/.gitkeep"
```

- [ ] **Step 5: Install dependencies**

Run:
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium firefox webkit
```

Expected: All packages install without error.

- [ ] **Step 6: Verify pytest discovers no tests yet (clean baseline)**

Run: `pytest --co -q`
Expected: `no tests ran` or `0 items`

---

## Task 2: Configuration System

**Files:**
- Create: `config/config.py`
- Create: `config/.env.dev`
- Create: `config/.env.staging`
- Create: `config/.env.prod`
- Create: `tests/unit/test_config.py`

- [ ] **Step 1: Write failing unit test for Config**

Create `tests/unit/test_config.py`:
```python
import os
import pytest
from config.config import load_config, Config


def test_load_config_returns_config_object():
    os.environ["ENV"] = "dev"
    cfg = load_config()
    assert isinstance(cfg, Config)


def test_config_has_required_fields():
    os.environ["ENV"] = "dev"
    cfg = load_config()
    assert cfg.base_url.startswith("http")
    assert cfg.api_base_url.startswith("http")
    assert isinstance(cfg.headless, bool)
    assert isinstance(cfg.timeout, int)
    assert cfg.timeout > 0


def test_config_reads_env_variable(monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.setenv("HEADLESS", "false")
    cfg = load_config()
    assert cfg.headless is False
```

- [ ] **Step 2: Run test to confirm failure**

Run: `pytest tests/unit/test_config.py -v`
Expected: `ModuleNotFoundError: No module named 'config.config'`

- [ ] **Step 3: Create `config/.env.dev`**

```
BASE_URL=https://www.saucedemo.com
API_BASE_URL=https://reqres.in/api
BROWSER=chromium
HEADLESS=true
TIMEOUT=30000
USERNAME=standard_user
PASSWORD=secret_sauce
SLOW_MO=0
```

- [ ] **Step 4: Create `config/.env.staging`**

```
BASE_URL=https://www.saucedemo.com
API_BASE_URL=https://reqres.in/api
BROWSER=chromium
HEADLESS=true
TIMEOUT=45000
USERNAME=standard_user
PASSWORD=secret_sauce
SLOW_MO=0
```

- [ ] **Step 5: Create `config/.env.prod`**

```
BASE_URL=https://www.saucedemo.com
API_BASE_URL=https://reqres.in/api
BROWSER=chromium
HEADLESS=true
TIMEOUT=60000
USERNAME=standard_user
PASSWORD=secret_sauce
SLOW_MO=0
```

- [ ] **Step 6: Implement `config/config.py`**

```python
from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv


@dataclass
class Config:
    base_url: str
    api_base_url: str
    browser: str
    headless: bool
    timeout: int
    username: str
    password: str
    slow_mo: int


def load_config() -> Config:
    env = os.getenv("ENV", "dev")
    env_file = Path(__file__).parent / f".env.{env}"
    load_dotenv(env_file, override=True)
    return Config(
        base_url=os.getenv("BASE_URL", "https://www.saucedemo.com"),
        api_base_url=os.getenv("API_BASE_URL", "https://reqres.in/api"),
        browser=os.getenv("BROWSER", "chromium"),
        headless=os.getenv("HEADLESS", "true").lower() == "true",
        timeout=int(os.getenv("TIMEOUT", "30000")),
        username=os.getenv("USERNAME", "standard_user"),
        password=os.getenv("PASSWORD", "secret_sauce"),
        slow_mo=int(os.getenv("SLOW_MO", "0")),
    )
```

- [ ] **Step 7: Run tests — confirm pass**

Run: `pytest tests/unit/test_config.py -v`
Expected: `3 passed`

---

## Task 3: Logger Utility

**Files:**
- Create: `utils/logger.py`

- [ ] **Step 1: Implement `utils/logger.py`**

```python
from pathlib import Path
from loguru import logger
import sys

Path("logs").mkdir(exist_ok=True)

logger.remove()
logger.add(
    sys.stdout,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    ),
    level="INFO",
    colorize=True,
)
logger.add(
    "logs/test_run_{time:YYYY-MM-DD}.log",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{line} - {message}",
    level="DEBUG",
    rotation="1 day",
    retention="7 days",
    enqueue=True,
)

log = logger
```

- [ ] **Step 2: Verify logger works in a quick sanity check**

Run:
```bash
python -c "from utils.logger import log; log.info('Logger OK'); log.debug('Debug OK')"
```
Expected: INFO line prints to stdout, no errors.

---

## Task 4: BasePage Core Component

**Files:**
- Create: `core/base_page.py`
- Create: `tests/unit/test_base_page.py`

- [ ] **Step 1: Write failing integration test for BasePage**

Create `tests/unit/test_base_page.py`:
```python
import pytest
from core.base_page import BasePage


@pytest.mark.ui
def test_base_page_navigate(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    assert "example" in base.get_url()


@pytest.mark.ui
def test_base_page_get_title(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    title = base.get_title()
    assert isinstance(title, str)
    assert len(title) > 0


@pytest.mark.ui
def test_base_page_is_visible(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    assert base.is_visible("h1")


@pytest.mark.ui
def test_base_page_get_text(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    text = base.get_text("h1")
    assert "Example" in text
```

- [ ] **Step 2: Run tests to confirm failure**

Run: `pytest tests/unit/test_base_page.py -v`
Expected: `ImportError` — `BasePage` does not exist yet.

- [ ] **Step 3: Implement `core/base_page.py`**

```python
from playwright.sync_api import Page
from typing import List
from utils.logger import log


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self._name = self.__class__.__name__

    def navigate(self, url: str) -> None:
        log.info(f"[{self._name}] Navigate → {url}")
        self.page.goto(url)
        self.page.wait_for_load_state("networkidle")

    def click(self, locator: str) -> None:
        log.info(f"[{self._name}] Click → {locator}")
        self.page.locator(locator).wait_for(state="visible")
        self.page.locator(locator).click()

    def fill(self, locator: str, text: str) -> None:
        log.info(f"[{self._name}] Fill '{locator}' = '{text}'")
        self.page.locator(locator).wait_for(state="visible")
        self.page.locator(locator).clear()
        self.page.locator(locator).fill(text)

    def get_text(self, locator: str) -> str:
        self.page.locator(locator).wait_for(state="visible")
        text = self.page.locator(locator).inner_text()
        log.debug(f"[{self._name}] Text from '{locator}': {text}")
        return text

    def get_all_texts(self, locator: str) -> List[str]:
        elements = self.page.locator(locator)
        return [elements.nth(i).inner_text() for i in range(elements.count())]

    def is_visible(self, locator: str) -> bool:
        return self.page.locator(locator).is_visible()

    def wait_for_element(self, locator: str, state: str = "visible", timeout: int = 30000) -> None:
        log.debug(f"[{self._name}] Wait for '{locator}' → {state}")
        self.page.locator(locator).wait_for(state=state, timeout=timeout)

    def select_option(self, locator: str, value: str) -> None:
        log.info(f"[{self._name}] Select '{value}' in '{locator}'")
        self.page.locator(locator).select_option(value)

    def upload_file(self, locator: str, file_path: str) -> None:
        log.info(f"[{self._name}] Upload '{file_path}' to '{locator}'")
        self.page.locator(locator).set_input_files(file_path)

    def get_title(self) -> str:
        return self.page.title()

    def get_url(self) -> str:
        return self.page.url

    def scroll_to_element(self, locator: str) -> None:
        self.page.locator(locator).scroll_into_view_if_needed()

    def hover(self, locator: str) -> None:
        log.info(f"[{self._name}] Hover → {locator}")
        self.page.locator(locator).hover()

    def press_key(self, locator: str, key: str) -> None:
        log.info(f"[{self._name}] Press '{key}' on '{locator}'")
        self.page.locator(locator).press(key)
```

- [ ] **Step 4: Create root-level `tests/conftest.py` (minimal — just imports fixtures)**

```python
import pytest
from pathlib import Path
from fixtures.browser_fixtures import config, browser_type_launch_args, browser_context_args  # noqa: F401
from fixtures.api_fixtures import api_context, auth_token  # noqa: F401


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
```

- [ ] **Step 5: Create `fixtures/browser_fixtures.py` (needed before tests can run)**

```python
import pytest
from config.config import load_config, Config


@pytest.fixture(scope="session")
def config() -> Config:
    return load_config()


@pytest.fixture(scope="session")
def browser_type_launch_args(config: Config) -> dict:
    return {
        "headless": config.headless,
        "slow_mo": config.slow_mo,
    }


@pytest.fixture(scope="function")
def browser_context_args(config: Config) -> dict:
    return {
        "viewport": {"width": 1920, "height": 1080},
        "base_url": config.base_url,
    }
```

- [ ] **Step 6: Create `fixtures/api_fixtures.py` (stub — will be expanded in Task 11)**

```python
import pytest
from playwright.sync_api import Playwright
from config.config import Config


@pytest.fixture(scope="session")
def api_context(playwright: Playwright, config: Config):
    context = playwright.request.new_context(
        base_url=config.api_base_url,
        extra_http_headers={"Content-Type": "application/json"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def auth_token(api_context, config: Config) -> str:
    response = api_context.post(
        "/login",
        data=f'{{"email": "{config.username}", "password": "{config.password}"}}',
    )
    if response.status == 200:
        return response.json().get("token", "")
    return ""
```

- [ ] **Step 7: Run BasePage tests — confirm pass**

Run: `pytest tests/unit/test_base_page.py -v --browser chromium`
Expected: `4 passed`

---

## Task 5: BaseApiClient Core Component

**Files:**
- Create: `core/base_api_client.py`
- Create: `tests/unit/test_base_api_client.py`

- [ ] **Step 1: Write failing integration test for BaseApiClient**

Create `tests/unit/test_base_api_client.py`:
```python
import pytest
from core.base_api_client import BaseApiClient


@pytest.mark.api
def test_get_returns_response(api_context, config):
    client = BaseApiClient(api_context, config.api_base_url)
    response = client.get("/users", params={"page": 1})
    assert response.status == 200


@pytest.mark.api
def test_post_returns_response(api_context, config):
    client = BaseApiClient(api_context, config.api_base_url)
    response = client.post("/users", data={"name": "Test", "job": "QA"})
    assert response.status == 201


@pytest.mark.api
def test_assert_status_passes_on_match(api_context, config):
    client = BaseApiClient(api_context, config.api_base_url)
    response = client.get("/users/2")
    BaseApiClient.assert_status(response, 200)


@pytest.mark.api
def test_assert_status_raises_on_mismatch(api_context, config):
    client = BaseApiClient(api_context, config.api_base_url)
    response = client.get("/users/9999")
    with pytest.raises(AssertionError, match="Expected status 200, got 404"):
        BaseApiClient.assert_status(response, 200)
```

- [ ] **Step 2: Run tests to confirm failure**

Run: `pytest tests/unit/test_base_api_client.py -v`
Expected: `ImportError` — `BaseApiClient` does not exist yet.

- [ ] **Step 3: Implement `core/base_api_client.py`**

```python
import json
from playwright.sync_api import APIRequestContext, APIResponse
from utils.logger import log


class BaseApiClient:
    def __init__(self, api_context: APIRequestContext, base_url: str):
        self.api_context = api_context
        self.base_url = base_url.rstrip("/")

    def _url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _log_request(self, method: str, url: str, data: dict = None) -> None:
        log.info(f"[API] {method} {url}")
        if data:
            log.debug(f"[API] Body: {json.dumps(data, indent=2)}")

    def _log_response(self, response: APIResponse) -> None:
        log.info(f"[API] ← {response.status} {response.url}")
        try:
            log.debug(f"[API] Response: {json.dumps(response.json(), indent=2)}")
        except Exception:
            log.debug(f"[API] Response: {response.text()}")

    def get(self, endpoint: str, params: dict = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("GET", url)
        response = self.api_context.get(url, params=params)
        self._log_response(response)
        return response

    def post(self, endpoint: str, data: dict = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("POST", url, data)
        response = self.api_context.post(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(data) if data else None,
        )
        self._log_response(response)
        return response

    def put(self, endpoint: str, data: dict = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("PUT", url, data)
        response = self.api_context.put(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(data) if data else None,
        )
        self._log_response(response)
        return response

    def delete(self, endpoint: str) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("DELETE", url)
        response = self.api_context.delete(url)
        self._log_response(response)
        return response

    @staticmethod
    def assert_status(response: APIResponse, expected: int) -> None:
        actual = response.status
        assert actual == expected, (
            f"Expected status {expected}, got {actual}. URL: {response.url}"
        )
```

- [ ] **Step 4: Run tests — confirm pass**

Run: `pytest tests/unit/test_base_api_client.py -v`
Expected: `4 passed`

---

## Task 6: Screenshot & Trace Helper

**Files:**
- Create: `utils/screenshot_helper.py`

- [ ] **Step 1: Implement `utils/screenshot_helper.py`**

```python
from pathlib import Path
from datetime import datetime
from playwright.sync_api import Page, BrowserContext
from utils.logger import log


def _safe_name(node_id: str) -> str:
    return node_id.replace("::", "_").replace("/", "_").replace("\\", "_")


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
```

- [ ] **Step 2: Update `tests/conftest.py` to wire screenshot capture on failure**

Replace contents of `tests/conftest.py`:
```python
import pytest
from utils.screenshot_helper import capture_screenshot
from fixtures.browser_fixtures import config, browser_type_launch_args, browser_context_args  # noqa: F401
from fixtures.api_fixtures import api_context, auth_token  # noqa: F401


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
    if rep.when == "call" and rep.failed:
        page = item.funcargs.get("page")
        if page:
            try:
                capture_screenshot(page, item.nodeid)
            except Exception as e:
                pass
```

---

## Task 7: Data Generator Utility

**Files:**
- Create: `utils/data_generator.py`
- Create: `tests/unit/test_data_generator.py`

- [ ] **Step 1: Write failing unit tests**

Create `tests/unit/test_data_generator.py`:
```python
from utils.data_generator import DataGenerator


def test_random_email_is_valid():
    email = DataGenerator.random_email()
    assert "@" in email
    assert "." in email


def test_random_name_is_string():
    name = DataGenerator.random_name()
    assert isinstance(name, str)
    assert len(name) > 0


def test_random_password_default_length():
    pwd = DataGenerator.random_password()
    assert len(pwd) >= 12


def test_random_password_custom_length():
    pwd = DataGenerator.random_password(length=20)
    assert len(pwd) == 20


def test_random_address_has_required_keys():
    addr = DataGenerator.random_address()
    assert "street" in addr
    assert "city" in addr
    assert "state" in addr
    assert "zip" in addr
```

- [ ] **Step 2: Run tests to confirm failure**

Run: `pytest tests/unit/test_data_generator.py -v`
Expected: `ImportError`

- [ ] **Step 3: Implement `utils/data_generator.py`**

```python
from faker import Faker

_fake = Faker()


class DataGenerator:
    @staticmethod
    def random_email() -> str:
        return _fake.email()

    @staticmethod
    def random_name() -> str:
        return _fake.name()

    @staticmethod
    def random_first_name() -> str:
        return _fake.first_name()

    @staticmethod
    def random_last_name() -> str:
        return _fake.last_name()

    @staticmethod
    def random_phone() -> str:
        return _fake.phone_number()

    @staticmethod
    def random_address() -> dict:
        return {
            "street": _fake.street_address(),
            "city": _fake.city(),
            "state": _fake.state(),
            "zip": _fake.zipcode(),
        }

    @staticmethod
    def random_password(length: int = 12) -> str:
        return _fake.password(length=length)

    @staticmethod
    def random_username() -> str:
        return _fake.user_name()
```

- [ ] **Step 4: Run tests — confirm pass**

Run: `pytest tests/unit/test_data_generator.py -v`
Expected: `5 passed`

---

## Task 8: Reusable UI Components

**Files:**
- Create: `components/navbar.py`
- Create: `components/modal.py`
- Create: `components/data_table.py`

- [ ] **Step 1: Implement `components/navbar.py`**

```python
from playwright.sync_api import Page
from core.base_page import BasePage


class Navbar(BasePage):
    MENU_BTN = "#react-burger-menu-btn"
    CLOSE_BTN = "#react-burger-cross-btn"
    LOGOUT_LINK = "#logout_sidebar_link"
    ALL_ITEMS_LINK = "#inventory_sidebar_link"
    ABOUT_LINK = "#about_sidebar_link"

    def __init__(self, page: Page):
        super().__init__(page)

    def open_menu(self) -> None:
        self.click(self.MENU_BTN)
        self.wait_for_element(self.LOGOUT_LINK)

    def close_menu(self) -> None:
        self.click(self.CLOSE_BTN)

    def logout(self) -> None:
        self.open_menu()
        self.click(self.LOGOUT_LINK)

    def go_to_all_items(self) -> None:
        self.open_menu()
        self.click(self.ALL_ITEMS_LINK)
```

- [ ] **Step 2: Implement `components/modal.py`**

```python
from playwright.sync_api import Page
from core.base_page import BasePage


class Modal(BasePage):
    """
    Generic modal component. Pass locator overrides for app-specific modals.
    Default selectors follow data-test attribute convention.
    """
    def __init__(
        self,
        page: Page,
        container: str = "[data-test='modal']",
        close_btn: str = "[data-test='modal-close']",
        confirm_btn: str = "[data-test='modal-confirm']",
        title: str = "[data-test='modal-title']",
    ):
        super().__init__(page)
        self._container = container
        self._close = close_btn
        self._confirm = confirm_btn
        self._title = title

    def is_open(self) -> bool:
        return self.is_visible(self._container)

    def get_title(self) -> str:
        return self.get_text(self._title)

    def close(self) -> None:
        self.click(self._close)

    def confirm(self) -> None:
        self.click(self._confirm)
```

- [ ] **Step 3: Implement `components/data_table.py`**

```python
from typing import List
from playwright.sync_api import Page
from core.base_page import BasePage


class DataTable(BasePage):
    """
    Generic table component. Pass the CSS selector for the <table> element.
    """
    def __init__(self, page: Page, table_selector: str):
        super().__init__(page)
        self._table = table_selector

    def get_row_count(self) -> int:
        return self.page.locator(f"{self._table} tbody tr").count()

    def get_cell_text(self, row: int, col: int) -> str:
        return self.page.locator(
            f"{self._table} tbody tr:nth-child({row}) td:nth-child({col})"
        ).inner_text()

    def get_column_values(self, col: int) -> List[str]:
        cells = self.page.locator(f"{self._table} tbody tr td:nth-child({col})")
        return [cells.nth(i).inner_text() for i in range(cells.count())]

    def get_headers(self) -> List[str]:
        headers = self.page.locator(f"{self._table} thead th")
        return [headers.nth(i).inner_text() for i in range(headers.count())]

    def find_row_with_text(self, text: str) -> int:
        rows = self.page.locator(f"{self._table} tbody tr")
        for i in range(rows.count()):
            if text in rows.nth(i).inner_text():
                return i + 1
        return -1
```

- [ ] **Step 4: Verify components import cleanly**

Run:
```bash
python -c "from components.navbar import Navbar; from components.modal import Modal; from components.data_table import DataTable; print('OK')"
```
Expected: `OK`

---

## Task 9: Sample App — Page Objects

**Files:**
- Create: `apps/sample_app/pages/login_page.py`
- Create: `apps/sample_app/pages/home_page.py`
- Create: `apps/sample_app/test_data/users.json`

Target app: **https://www.saucedemo.com** (public Sauce Labs demo — purpose-built for automation practice)

- [ ] **Step 1: Create `apps/sample_app/test_data/users.json`**

```json
{
  "valid_user": {
    "username": "standard_user",
    "password": "secret_sauce"
  },
  "locked_user": {
    "username": "locked_out_user",
    "password": "secret_sauce"
  },
  "invalid_user": {
    "username": "invalid_user",
    "password": "wrong_password"
  },
  "performance_glitch_user": {
    "username": "performance_glitch_user",
    "password": "secret_sauce"
  }
}
```

- [ ] **Step 2: Implement `apps/sample_app/pages/login_page.py`**

```python
from playwright.sync_api import Page
from core.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = "#user-name"
    PASSWORD = "#password"
    LOGIN_BTN = "#login-button"
    ERROR_MSG = "[data-test='error']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page)
        self._base_url = base_url

    def open(self) -> "LoginPage":
        self.navigate(self._base_url)
        return self

    def login(self, username: str, password: str) -> None:
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MSG)

    def is_error_visible(self) -> bool:
        return self.is_visible(self.ERROR_MSG)
```

- [ ] **Step 3: Implement `apps/sample_app/pages/home_page.py`**

```python
from typing import List
from playwright.sync_api import Page
from core.base_page import BasePage


class HomePage(BasePage):
    INVENTORY = "#inventory_container"
    ITEM_NAME = ".inventory_item_name"
    ITEM_PRICE = ".inventory_item_price"
    SORT_DROPDOWN = "[data-test='product_sort_container']"
    CART_BADGE = ".shopping_cart_badge"
    ADD_TO_CART_BTNS = "[data-test^='add-to-cart']"
    CART_LINK = ".shopping_cart_link"

    def __init__(self, page: Page):
        super().__init__(page)

    def is_loaded(self) -> bool:
        return self.is_visible(self.INVENTORY)

    def get_product_names(self) -> List[str]:
        return self.get_all_texts(self.ITEM_NAME)

    def get_product_prices(self) -> List[str]:
        return self.get_all_texts(self.ITEM_PRICE)

    def get_product_count(self) -> int:
        return self.page.locator(self.ITEM_NAME).count()

    def sort_by(self, option: str) -> None:
        self.select_option(self.SORT_DROPDOWN, option)

    def add_first_item_to_cart(self) -> None:
        self.page.locator(self.ADD_TO_CART_BTNS).first.click()

    def get_cart_count(self) -> int:
        if self.is_visible(self.CART_BADGE):
            return int(self.get_text(self.CART_BADGE))
        return 0

    def go_to_cart(self) -> None:
        self.click(self.CART_LINK)
```

- [ ] **Step 4: Verify page objects import cleanly**

Run:
```bash
python -c "from apps.sample_app.pages.login_page import LoginPage; from apps.sample_app.pages.home_page import HomePage; print('OK')"
```
Expected: `OK`

---

## Task 10: UI Smoke Tests

**Files:**
- Create: `tests/ui/sample_app/test_login.py`
- Create: `tests/ui/sample_app/test_home_page.py`

- [ ] **Step 1: Create `tests/ui/sample_app/test_login.py`**

```python
import json
import pytest
from pathlib import Path
from apps.sample_app.pages.login_page import LoginPage
from apps.sample_app.pages.home_page import HomePage

_DATA = json.loads(
    (Path(__file__).parents[3] / "apps/sample_app/test_data/users.json").read_text()
)


@pytest.mark.ui
@pytest.mark.smoke
class TestLogin:
    def test_valid_login_lands_on_home(self, page, config):
        login = LoginPage(page, config.base_url)
        home = HomePage(page)

        login.open().login(
            _DATA["valid_user"]["username"],
            _DATA["valid_user"]["password"],
        )

        assert home.is_loaded(), "Home page inventory should be visible after valid login"

    def test_locked_out_user_sees_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login(
            _DATA["locked_user"]["username"],
            _DATA["locked_user"]["password"],
        )

        assert login.is_error_visible()
        assert "locked out" in login.get_error_message().lower()

    def test_invalid_credentials_show_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login(
            _DATA["invalid_user"]["username"],
            _DATA["invalid_user"]["password"],
        )

        assert login.is_error_visible()
        assert "do not match" in login.get_error_message().lower()

    def test_empty_username_shows_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login("", "secret_sauce")

        assert login.is_error_visible()
        assert "Username is required" in login.get_error_message()
```

- [ ] **Step 2: Create `tests/ui/sample_app/test_home_page.py`**

```python
import json
import pytest
from pathlib import Path
from apps.sample_app.pages.login_page import LoginPage
from apps.sample_app.pages.home_page import HomePage

_DATA = json.loads(
    (Path(__file__).parents[3] / "apps/sample_app/test_data/users.json").read_text()
)


@pytest.fixture(autouse=True)
def logged_in(page, config):
    login = LoginPage(page, config.base_url)
    login.open().login(
        _DATA["valid_user"]["username"],
        _DATA["valid_user"]["password"],
    )
    return HomePage(page)


@pytest.mark.ui
@pytest.mark.smoke
class TestHomePage:
    def test_home_shows_six_products(self, logged_in):
        assert logged_in.get_product_count() == 6

    def test_add_item_updates_cart_badge(self, logged_in):
        logged_in.add_first_item_to_cart()
        assert logged_in.get_cart_count() == 1

    def test_sort_by_price_low_to_high(self, logged_in):
        logged_in.sort_by("lohi")
        prices = logged_in.get_product_prices()
        numeric = [float(p.replace("$", "")) for p in prices]
        assert numeric == sorted(numeric), "Products should be sorted low → high"

    def test_sort_by_name_a_to_z(self, logged_in):
        logged_in.sort_by("az")
        names = logged_in.get_product_names()
        assert names == sorted(names), "Products should be sorted A → Z"
```

- [ ] **Step 3: Run UI smoke tests**

Run: `pytest tests/ui/ -m smoke -v --browser chromium`
Expected: `8 passed` (4 login + 4 home)

---

## Task 11: API Smoke Tests

**Files:**
- Create: `tests/api/sample_app/test_users_api.py`

Target API: **https://reqres.in/api** (public REST API purpose-built for testing)

- [ ] **Step 1: Create `tests/api/sample_app/test_users_api.py`**

```python
import pytest
from core.base_api_client import BaseApiClient


@pytest.mark.api
@pytest.mark.smoke
class TestUsersApi:
    def test_list_users_returns_200(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users", params={"page": 1})
        BaseApiClient.assert_status(response, 200)
        body = response.json()
        assert "data" in body
        assert len(body["data"]) > 0

    def test_get_single_user_returns_correct_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users/2")
        BaseApiClient.assert_status(response, 200)
        assert response.json()["data"]["id"] == 2

    def test_get_nonexistent_user_returns_404(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users/9999")
        BaseApiClient.assert_status(response, 404)

    def test_create_user_returns_201_with_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.post("/users", data={"name": "Jane QA", "job": "Automation Engineer"})
        BaseApiClient.assert_status(response, 201)
        body = response.json()
        assert body["name"] == "Jane QA"
        assert "id" in body

    def test_update_user_returns_200(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.put("/users/2", data={"name": "Updated Name", "job": "Lead QA"})
        BaseApiClient.assert_status(response, 200)
        assert response.json()["name"] == "Updated Name"

    def test_delete_user_returns_204(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.delete("/users/2")
        BaseApiClient.assert_status(response, 204)
```

- [ ] **Step 2: Run API tests**

Run: `pytest tests/api/ -m smoke -v`
Expected: `6 passed`

- [ ] **Step 3: Run full smoke suite (UI + API together)**

Run: `pytest -m smoke -v --browser chromium`
Expected: `14 passed` (8 UI + 6 API)

---

## Task 12: GitHub Actions Workflow

**Files:**
- Create: `.github/workflows/playwright-tests.yml`

- [ ] **Step 1: Create `.github/workflows/playwright-tests.yml`**

```yaml
name: Playwright Tests

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        browser: [chromium, firefox, webkit]

    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: "pip"

      - name: Install Python dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Install Playwright browsers
        run: playwright install --with-deps ${{ matrix.browser }}

      - name: Run smoke tests
        env:
          ENV: dev
          BROWSER: ${{ matrix.browser }}
          HEADLESS: "true"
        run: pytest -m smoke --browser ${{ matrix.browser }} -v

      - name: Upload Allure results
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: allure-results-${{ matrix.browser }}
          path: allure-results/
          retention-days: 7

      - name: Upload HTML report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: pytest-html-${{ matrix.browser }}
          path: reports/report.html
          retention-days: 7

      - name: Upload failure screenshots
        if: failure()
        uses: actions/upload-artifact@v4
        with:
          name: screenshots-${{ matrix.browser }}
          path: reports/screenshots/
          retention-days: 3
```

- [ ] **Step 2: Create `.github/workflows/` directory structure on disk**

Run:
```bash
New-Item -ItemType Directory -Force ".github/workflows" | Out-Null
```

---

## Task 13: Jenkinsfile

**Files:**
- Create: `Jenkinsfile`

- [ ] **Step 1: Create `Jenkinsfile`**

```groovy
pipeline {
    agent any

    parameters {
        choice(
            name: 'ENV',
            choices: ['dev', 'staging', 'prod'],
            description: 'Target environment'
        )
        choice(
            name: 'BROWSER',
            choices: ['chromium', 'firefox', 'webkit'],
            description: 'Browser to test against'
        )
        choice(
            name: 'MARKER',
            choices: ['smoke', 'regression', 'ui', 'api'],
            description: 'pytest marker filter'
        )
    }

    environment {
        PYTHON = 'python3'
        VENV_DIR = '.venv'
    }

    stages {
        stage('Setup') {
            steps {
                sh """
                    ${PYTHON} -m venv ${VENV_DIR}
                    . ${VENV_DIR}/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    playwright install --with-deps ${params.BROWSER}
                """
            }
        }

        stage('Run Tests') {
            steps {
                sh """
                    . ${VENV_DIR}/bin/activate
                    ENV=${params.ENV} \\
                    BROWSER=${params.BROWSER} \\
                    HEADLESS=true \\
                    pytest -m ${params.MARKER} \\
                        --browser ${params.BROWSER} \\
                        -v \\
                        --junitxml=reports/junit.xml
                """
            }
        }
    }

    post {
        always {
            allure([
                includeProperties: false,
                jdk: '',
                reportBuildPolicy: 'ALWAYS',
                results: [[path: 'allure-results']]
            ])
            publishHTML([
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Pytest HTML Report'
            ])
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
            archiveArtifacts(
                artifacts: 'reports/**/*,allure-results/**/*',
                allowEmptyArchive: true
            )
        }
        cleanup {
            sh "rm -rf ${VENV_DIR}"
        }
    }
}
```

---

## Task 14: FRAMEWORK.md — Full Onboarding Documentation

**Files:**
- Create: `FRAMEWORK.md`

- [ ] **Step 1: Create `FRAMEWORK.md`**

Write the full file at `FRAMEWORK.md`. This is the most important deliverable for team onboarding. Full content follows in the next step.

- [ ] **Step 2: Content for `FRAMEWORK.md`**

The file must contain these 13 sections (see spec `docs/superpowers/specs/2026-12-14-playwright-python-framework-design.md` §10 for the outline). Write the complete content covering:

1. **Framework Overview** — architecture philosophy, the layered model, what makes it multi-project
2. **Prerequisites & Setup** — exact Python version, venv creation, pip install, playwright install
3. **Project Structure Walkthrough** — every directory explained
4. **Adding a New Application** — step-by-step walkthrough
5. **Writing Your First UI Test** — annotated example
6. **Writing Your First API Test** — annotated example
7. **Configuration & Environments** — .env files, ENV variable, adding new environments
8. **Running Tests** — all CLI examples (single, suite, browser, env, parallel, markers)
9. **Understanding Reports** — Allure, playwright traces, pytest-html
10. **CI/CD Integration** — GitHub Actions and Jenkins explained
11. **Adding Custom Fixtures** — how to extend conftest
12. **Best Practices & Conventions** — naming, test isolation, assertion placement
13. **Troubleshooting** — common errors and fixes

Full content is written in Task 14 of execution.

---

## Task 15: Final Verification

- [ ] **Step 1: Run all unit tests**

Run: `pytest tests/unit/ -v`
Expected: All unit tests pass.

- [ ] **Step 2: Run full smoke suite on Chromium**

Run: `pytest -m smoke -v --browser chromium`
Expected: `14 passed`

- [ ] **Step 3: Run API tests standalone**

Run: `pytest -m api -v`
Expected: `6 passed`

- [ ] **Step 4: Run parallel execution test**

Run: `pytest -m smoke -v --browser chromium -n 4`
Expected: `14 passed` (faster via 4 workers)

- [ ] **Step 5: Verify report artifacts are generated**

Run: `pytest -m smoke --browser chromium -v`
Then check:
- `reports/report.html` exists
- `allure-results/` has `.json` files

- [ ] **Step 6: Confirm collection across all test types**

Run: `pytest --co -q`
Expected: All `tests/ui/`, `tests/api/`, `tests/unit/` items listed, no import errors.

---

## Self-Review Against Spec

| Spec Section | Covered In |
|---|---|
| Mixed app types (SPA/MPA/API) | BasePage + BaseApiClient (Tasks 4–5) |
| Allure reporting | pytest.ini addopts (Task 1) |
| Playwright HTML report | pytest.ini `--tracing/--screenshot/--video` (Task 1) |
| pytest-html | pytest.ini `--html` (Task 1) |
| GitHub Actions | Task 12 |
| Jenkins | Task 13 |
| Hybrid POM + API + Fixtures | Tasks 4,5,8,9 |
| .env per environment | Task 2 |
| Screenshot on failure | Task 6 + conftest hook |
| Parallel execution (xdist) | pytest.ini, Task 15 Step 4 |
| Multi-browser | pytest-playwright `--browser` flag |
| Reusable components | Task 8 |
| Data generator | Task 7 |
| Onboarding FRAMEWORK.md | Task 14 |
| Sample app page objects | Task 9 |
| Sample UI tests | Task 10 |
| Sample API tests | Task 11 |
