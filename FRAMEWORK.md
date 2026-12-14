# Playwright Python Framework

> **Onboarding guide for new team members.** Everything you need to contribute tests from day one.

---

## Table of Contents

1. [Framework Overview](#1-framework-overview)
2. [Prerequisites & Setup](#2-prerequisites--setup)
3. [Project Structure Walkthrough](#3-project-structure-walkthrough)
4. [Adding a New Application](#4-adding-a-new-application)
5. [Writing Your First UI Test](#5-writing-your-first-ui-test)
6. [Writing Your First API Test](#6-writing-your-first-api-test)
7. [Configuration & Environments](#7-configuration--environments)
8. [Running Tests](#8-running-tests)
9. [Understanding Reports](#9-understanding-reports)
10. [CI/CD Integration](#10-cicd-integration)
11. [Adding Custom Fixtures](#11-adding-custom-fixtures)
12. [Best Practices & Conventions](#12-best-practices--conventions)
13. [Troubleshooting](#13-troubleshooting)

---

## 1. Framework Overview

### What This Framework Is

This is a **multi-application Playwright automation framework** built on Python 3.12+ and pytest. It provides a reusable engine for UI browser tests and REST API tests that scales to any number of applications without framework changes.

**Problem it solves:** Automation teams often build a new framework from scratch for each application, duplicating infrastructure code (waits, logging, screenshots, CI pipelines, environment handling). This framework inverts that — the infrastructure lives once in the core layer, and each application contributes only its own Page Objects and test data.

### Layered Architecture Philosophy

The framework is split into two distinct layers:

**Core engine (shared, never app-specific):**
- `core/` — Base classes that wrap Playwright with smart waits and logging
- `fixtures/` — pytest fixtures for browser lifecycle and API context
- `components/` — Reusable UI components (navbar, modals, tables)
- `utils/` — Cross-cutting utilities (logger, screenshots, data generation)
- `config/` — Environment-aware configuration loader

**Application modules (one per app under test):**
- `apps/<app_name>/pages/` — Page Objects specific to that app
- `apps/<app_name>/test_data/` — JSON test data files for that app
- `tests/ui/<app_name>/` — UI test files for that app
- `tests/api/<app_name>/` — API test files for that app

**Adding a new application means dropping a folder into `apps/` and writing test files in `tests/`. The core engine requires zero changes.**

### Key Design Principles

| Principle | Rule |
|---|---|
| Page Object Model | Every page/screen has a dedicated Python class extending `BasePage` |
| No assertions in Page Objects | POs return data; tests decide what is correct |
| No raw Playwright in tests | Tests interact only via Page Objects or `BaseApiClient` |
| Smart waits everywhere | `BasePage` waits for visibility before every action — no `sleep()` ever |
| Logged actions | Every `BasePage` method logs what it does via loguru |
| Fail-fast screenshots | A pytest hook captures a full-page screenshot on any test failure automatically |
| Environment agnostic | Tests run against dev, staging, or prod by changing one env var |

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        TEST LAYER                               │
│  tests/ui/sample_app/   tests/api/sample_app/   tests/unit/     │
└────────────────────────────┬────────────────────────────────────┘
                             │ uses
┌────────────────────────────▼────────────────────────────────────┐
│                    APPLICATION LAYER                            │
│  apps/sample_app/pages/LoginPage, HomePage                      │
│  apps/sample_app/test_data/users.json                           │
│  apps/my_app/pages/...  (your new app goes here)                │
└──────────┬──────────────────────────────────┬───────────────────┘
           │ extends                          │ uses
┌──────────▼──────────┐          ┌────────────▼────────────────────┐
│     CORE LAYER      │          │       COMPONENT LAYER           │
│  core/BasePage      │          │  components/Navbar              │
│  core/BaseApiClient │          │  components/Modal               │
└──────────┬──────────┘          │  components/DataTable           │
           │ uses                └─────────────────────────────────┘
┌──────────▼──────────────────────────────────────────────────────┐
│                     SUPPORT LAYER                               │
│  fixtures/browser_fixtures.py   fixtures/api_fixtures.py        │
│  utils/logger.py                utils/screenshot_helper.py      │
│  utils/data_generator.py        config/config.py                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Prerequisites & Setup

### Requirements

| Requirement | Version |
|---|---|
| Python | 3.12 or higher |
| pip | Latest (upgraded during setup) |
| Git | Any recent version |

### Step-by-Step Setup

**1. Clone the repository**

```bash
git clone <repository-url>
cd Playwright_Python_Framework
```

**2. Create and activate a virtual environment**

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install Python dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**4. Install Playwright browsers**

```bash
playwright install chromium firefox webkit
```

> **Note:** In CI environments use `playwright install --with-deps chromium` to also install OS-level browser dependencies.

**5. Verify setup**

Run pytest in collection-only mode (no tests execute). You should see all test files listed with no errors:

```bash
pytest --co -q
```

Expected output excerpt:

```
tests/ui/sample_app/test_login.py::TestLogin::test_valid_login_lands_on_home
tests/ui/sample_app/test_login.py::TestLogin::test_locked_out_user_sees_error
tests/ui/sample_app/test_home_page.py::TestHomePage::test_home_page_loads
tests/api/sample_app/test_users_api.py::TestUsersApi::test_list_users_returns_200
...
```

If collection succeeds, your environment is ready.

---

## 3. Project Structure Walkthrough

```
Playwright_Python_Framework/
├── apps/                        # One sub-folder per application under test
│   └── sample_app/
│       ├── pages/               # Page Objects for this app only
│       │   ├── login_page.py
│       │   └── home_page.py
│       └── test_data/           # JSON test credentials and fixtures
│           └── users.json
├── core/                        # Shared base classes — never app-specific
│   ├── base_page.py             # BasePage: wraps all Playwright actions
│   └── base_api_client.py       # BaseApiClient: wraps APIRequestContext
├── components/                  # Reusable UI components shared across apps
│   ├── navbar.py
│   ├── modal.py
│   └── data_table.py
├── fixtures/                    # pytest fixtures for browser and API setup
│   ├── browser_fixtures.py      # config, browser_type_launch_args, browser_context_args
│   └── api_fixtures.py          # api_context, auth_token
├── utils/                       # Cross-cutting utilities
│   ├── logger.py                # loguru singleton — import log from utils.logger
│   ├── screenshot_helper.py     # capture_screenshot(), capture_trace()
│   └── data_generator.py        # DataGenerator: Faker-backed test data
├── config/                      # Environment configuration
│   ├── config.py                # load_config() → Config dataclass
│   ├── .env.dev                 # Dev environment variables
│   ├── .env.staging             # Staging overrides
│   └── .env.prod                # Production overrides
├── tests/                       # All test files
│   ├── conftest.py              # Root conftest: imports fixtures, failure hook
│   ├── unit/                    # Unit tests for framework components themselves
│   ├── ui/
│   │   └── sample_app/          # UI tests mirror apps/ structure
│   │       ├── test_login.py
│   │       └── test_home_page.py
│   └── api/
│       └── sample_app/          # API tests mirror apps/ structure
│           └── test_users_api.py
├── .github/
│   └── workflows/
│       └── playwright-tests.yml # GitHub Actions CI workflow
├── Jenkinsfile                  # Jenkins declarative pipeline
├── pytest.ini                   # pytest config: paths, addopts, markers
└── requirements.txt             # Python dependencies
```

### Directory Purpose Guide

| Directory | Put here | Do NOT put here |
|---|---|---|
| `apps/<app>/pages/` | Page Objects for that specific app | Assertions, raw Playwright calls |
| `apps/<app>/test_data/` | JSON test data, credentials | Python test logic |
| `core/` | Base classes used by all Page Objects | App-specific selectors or logic |
| `components/` | UI components reused across multiple apps | Single-use page sections |
| `fixtures/` | pytest fixture functions | Test logic, assertions |
| `utils/` | Stateless helper functions and classes | Business logic, page interactions |
| `config/` | `.env.*` files and the `Config` dataclass | Hardcoded URLs or secrets |
| `tests/ui/<app>/` | UI test classes | Page Object definitions |
| `tests/api/<app>/` | API test classes | Browser interactions |
| `tests/unit/` | Tests for framework utilities themselves | App integration tests |

---

## 4. Adding a New Application

Adding a new application requires four steps. The core engine needs no changes.

### Step 1 — Create the app directory structure

```bash
mkdir -p apps/my_app/pages
mkdir -p apps/my_app/test_data
mkdir -p tests/ui/my_app
mkdir -p tests/api/my_app
```

### Step 2 — Write a Page Object

Every Page Object extends `BasePage`. Selectors are class-level constants. Methods encapsulate interactions; they never assert.

```python
# apps/my_app/pages/product_page.py
from playwright.sync_api import Page
from core.base_page import BasePage


class ProductPage(BasePage):
    # Selectors as class-level constants (data-test attributes preferred)
    PRODUCT_TITLE = "[data-test='product-title']"
    ADD_TO_CART_BTN = "[data-test='add-to-cart']"
    QUANTITY_INPUT = "[data-test='quantity']"
    SUCCESS_BANNER = "[data-test='success-message']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page)
        self._base_url = base_url

    def open(self, product_id: int) -> "ProductPage":
        self.navigate(f"{self._base_url}/products/{product_id}")
        return self

    def get_title(self) -> str:
        return self.get_text(self.PRODUCT_TITLE)

    def set_quantity(self, qty: int) -> "ProductPage":
        self.fill(self.QUANTITY_INPUT, str(qty))
        return self

    def add_to_cart(self) -> "ProductPage":
        self.click(self.ADD_TO_CART_BTN)
        return self

    def is_success_banner_visible(self) -> bool:
        return self.is_visible(self.SUCCESS_BANNER)

    def get_success_message(self) -> str:
        return self.get_text(self.SUCCESS_BANNER)
```

**Page Object rules:**
- Constructor receives `page: Page` (and `base_url` if the page navigates directly)
- Call `super().__init__(page)` — never store a raw `page` without going through `BasePage`
- Return `self` from action methods to enable method chaining
- Methods that read data return the data; methods that act return `self` or `None`

### Step 3 — Add test data

```json
// apps/my_app/test_data/products.json
{
  "valid_product": {
    "id": 1,
    "name": "Sauce Labs Backpack",
    "price": "$29.99"
  },
  "out_of_stock_product": {
    "id": 999,
    "name": "Nonexistent Item"
  }
}
```

### Step 4 — Write the first test file

```python
# tests/ui/my_app/test_product_page.py
import json
import pytest
from pathlib import Path
from apps.my_app.pages.product_page import ProductPage

_DATA = json.loads(
    (Path(__file__).parents[3] / "apps/my_app/test_data/products.json").read_text()
)


@pytest.mark.ui
@pytest.mark.smoke
class TestProductPage:
    def test_product_title_is_displayed(self, page, config):
        product = ProductPage(page, config.base_url)
        product.open(_DATA["valid_product"]["id"])

        title = product.get_title()

        assert title == _DATA["valid_product"]["name"]

    def test_add_to_cart_shows_success_banner(self, page, config):
        product = ProductPage(page, config.base_url)
        product.open(_DATA["valid_product"]["id"])

        product.set_quantity(2).add_to_cart()

        assert product.is_success_banner_visible(), "Success banner should appear after adding to cart"
```

Your new tests are immediately discoverable by pytest because `pytest.ini` sets `testpaths = tests`.

---

## 5. Writing Your First UI Test

### Complete Annotated Example

```python
# tests/ui/sample_app/test_login.py
import json
import pytest
from pathlib import Path
from apps.sample_app.pages.login_page import LoginPage
from apps.sample_app.pages.home_page import HomePage

# Load test data at module level (once per session, not per test)
_DATA = json.loads(
    (Path(__file__).parents[3] / "apps/sample_app/test_data/users.json").read_text()
)


# Mark the whole class: every method in this class gets both markers.
# pytest -m ui       → runs this class
# pytest -m smoke    → runs this class
@pytest.mark.ui
@pytest.mark.smoke
class TestLogin:

    # `page` is provided by pytest-playwright.
    # `config` is our session-scoped fixture from fixtures/browser_fixtures.py.
    # You never instantiate browsers or contexts yourself.
    def test_valid_login_lands_on_home(self, page, config):
        # Instantiate Page Objects, passing the shared `page` and config values
        login = LoginPage(page, config.base_url)
        home = HomePage(page)

        # Act: open the page and log in
        login.open().login(
            _DATA["valid_user"]["username"],
            _DATA["valid_user"]["password"],
        )

        # Assert: in the TEST, never in the Page Object
        assert home.is_loaded(), "Home page inventory should be visible after valid login"

    def test_locked_out_user_sees_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login(
            _DATA["locked_user"]["username"],
            _DATA["locked_user"]["password"],
        )

        # get_error_message() waits for the message to appear
        assert "locked out" in login.get_error_message().lower()
```

### The Fixture Chain Explained

When a test method declares `page` and `config`, pytest resolves this chain:

```
ENV variable
    └── load_config()                     [config fixture, session scope]
            ├── browser_type_launch_args  [session scope — headless, slow_mo]
            └── browser_context_args      [session scope  — viewport, base_url]
                    └── pytest-playwright manages browser → context → page
                            └── page      [function scope — fresh page per test]
```

- **`config`** (session scope): loaded once per test session from `.env.{ENV}`, returns a `Config` dataclass
- **`browser_type_launch_args`** (session scope): consumed by pytest-playwright to launch the browser process
- **`browser_context_args`** (session scope): consumed by pytest-playwright to create a fresh browser context per test
- **`page`** (function scope): a fresh page inside a fresh context — full isolation between tests

You never call `playwright.chromium.launch()` in a test. pytest-playwright handles the entire lifecycle.

### Markers Explained

Markers are defined in `pytest.ini` and applied with `@pytest.mark.<name>`:

| Marker | Purpose |
|---|---|
| `@pytest.mark.ui` | Tags this as a browser/UI test |
| `@pytest.mark.api` | Tags this as an API test (no browser needed) |
| `@pytest.mark.smoke` | Critical happy-path tests — run first after every deploy |
| `@pytest.mark.regression` | Full regression suite — run before releases |

You can stack multiple markers on one test or class.

---

## 6. Writing Your First API Test

### Complete Annotated Example

```python
# tests/api/sample_app/test_users_api.py
import pytest
from core.base_api_client import BaseApiClient


# api tests do not need a browser — no `page` fixture
@pytest.mark.api
@pytest.mark.smoke
class TestUsersApi:

    # `api_context` is a session-scoped Playwright APIRequestContext.
    # `config` provides base URLs and credentials.
    def test_list_users_returns_200(self, api_context, config):
        # Wrap the context in BaseApiClient for logging and URL construction
        client = BaseApiClient(api_context, config.api_base_url)

        # client.get() logs the request and response, then returns APIResponse
        response = client.get("/users", params={"page": 1})

        # assert_status is a static helper with a clear failure message
        BaseApiClient.assert_status(response, 200)

        body = response.json()
        assert "data" in body
        assert len(body["data"]) > 0

    def test_get_single_user_returns_correct_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users/2")
        BaseApiClient.assert_status(response, 200)
        assert response.json()["data"]["id"] == 2

    def test_create_user_returns_201_with_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.post("/users", data={"name": "Jane QA", "job": "Automation Engineer"})
        BaseApiClient.assert_status(response, 201)
        body = response.json()
        assert body["name"] == "Jane QA"
        assert "id" in body
```

### The `api_context` Fixture Explained

Defined in `fixtures/api_fixtures.py`:

```python
@pytest.fixture(scope="session")
def api_context(playwright: Playwright, config: Config):
    headers = {"Content-Type": "application/json"}
    if config.api_key:
        headers["x-api-key"] = config.api_key
    context = playwright.request.new_context(
        base_url=config.api_base_url,
        extra_http_headers=headers,
        timeout=config.timeout,
    )
    yield context
    context.dispose()
```

- **Session scoped** — one HTTP client for the entire test run (efficient)
- Sets `Content-Type: application/json` on every request by default, and `x-api-key` when `API_KEY` is set
- Call it through `BaseApiClient`: passing it a path with a leading slash drops the `/api` part of the base URL
- `playwright.request.new_context` gives you Playwright's built-in HTTP client with full logging and response handling

### `BaseApiClient` Methods

| Method | Description |
|---|---|
| `client.get(endpoint, params=None)` | HTTP GET with optional query params |
| `client.post(endpoint, data=None)` | HTTP POST with JSON body |
| `client.put(endpoint, data=None)` | HTTP PUT with JSON body |
| `client.delete(endpoint)` | HTTP DELETE |
| `BaseApiClient.assert_status(response, expected)` | Asserts status code with a descriptive failure message |

### The `auth_token` Fixture

If your API requires authentication, use the `auth_token` fixture. It posts `APP_USERNAME` and `PASSWORD` to `/login` and fails the test setup if the login is rejected:

```python
def test_protected_endpoint(self, api_context, auth_token, config):
    client = BaseApiClient(api_context, config.api_base_url)
    response = api_context.get(
        f"{config.api_base_url}/protected",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    BaseApiClient.assert_status(response, 200)
```

---

## 7. Configuration & Environments

### How Environment Files Work

The framework uses `python-dotenv` to load environment variables from `.env.*` files in the `config/` directory. The active environment is selected by the `ENV` environment variable (defaults to `dev`).

```
ENV=dev      →  config/.env.dev      (default)
ENV=staging  →  config/.env.staging
ENV=prod     →  config/.env.prod
```

### How the Config Is Loaded

`load_config()` reads `config/.env.{ENV}` and returns a `Config` dataclass. It does not change the process environment. An `ENV` with no matching file, or an invalid `HEADLESS`, `TIMEOUT` or `SLOW_MO`, stops the run with an error.

### Which Value Wins

1. A non-empty variable in the process environment
2. The value in the `.env` file
3. The default in `config.py`

Locally, `.env.dev` supplies the values. In CI, variables set in GitHub Actions or Jenkins take precedence, so you never need to modify `.env` files for CI. Set secrets in your CI platform.

### Config Variables Reference

| Variable | Default (dev) | Description |
|---|---|---|
| `BASE_URL` | `https://www.saucedemo.com` | Root URL for UI tests |
| `API_BASE_URL` | `https://reqres.in/api` | Root URL for API tests |
| `BROWSER` | `chromium` | Browser to use if not passed via `--browser` |
| `HEADLESS` | `true` | Run browser headlessly (`true`/`false`, `1`/`0`, `yes`/`no`, `on`/`off`) |
| `TIMEOUT` | `30000` | Default timeout in milliseconds for page actions, navigation and API calls |
| `API_KEY` | *(empty)* | Sent as the `x-api-key` header on API calls when set |
| `APP_USERNAME` | `standard_user` | Default test username (not `USERNAME`, which Windows sets to the OS account) |
| `PASSWORD` | `secret_sauce` | Default test password |
| `SLOW_MO` | `0` | Milliseconds to slow down each action (useful for debugging) |

### Environment Comparison

| Variable | dev | staging | prod |
|---|---|---|---|
| `TIMEOUT` | 30000 ms | 45000 ms | 60000 ms |
| `HEADLESS` | true | true | true |

### Adding a New Environment

1. Create `config/.env.uat` with the values for the new environment
2. Run with `ENV=uat pytest -m smoke --browser chromium`
3. No other changes required

---

## 8. Running Tests

All commands are run from the **project root directory**.

### Quick Reference

```bash
# Run all smoke tests (Chromium)
pytest -m smoke --browser chromium

# Run only API tests (no browser needed)
pytest -m api

# Run only UI tests
pytest -m ui --browser chromium

# Run the full regression suite
pytest -m regression --browser chromium

# Run against staging environment
ENV=staging pytest -m smoke --browser chromium

# Run against production environment
ENV=prod pytest -m smoke --browser chromium
```

### Browser Selection

Pass `--browser` to select the browser, or set `BROWSER`; the flag wins. Valid values: `chromium`, `firefox`, `webkit`.

```bash
# Single browser
pytest -m smoke --browser firefox

# All three browsers in one command (sequential)
pytest -m smoke --browser chromium --browser firefox --browser webkit
```

### Parallel Execution

Use `-n` (from pytest-xdist) to run tests in parallel across worker processes.

```bash
# 4 parallel workers
pytest -m smoke --browser chromium -n 4

# Auto-detect CPU count
pytest -m smoke --browser chromium -n auto
```

> **Note:** Each worker gets its own browser context. Tests must be fully independent (see [Best Practices](#12-best-practices--conventions)).

### Running a Specific Test

```bash
# Single test method
pytest tests/ui/sample_app/test_login.py::TestLogin::test_valid_login_lands_on_home --browser chromium

# Single test file
pytest tests/ui/sample_app/test_login.py --browser chromium

# Single test class
pytest tests/ui/sample_app/test_login.py::TestLogin --browser chromium
```

### Headed Mode (Visible Browser)

Useful for debugging. Override `HEADLESS` inline:

```bash
HEADLESS=false pytest tests/ui/sample_app/test_login.py::TestLogin::test_valid_login_lands_on_home --browser chromium
```

Or pass `--headed`, which wins over `HEADLESS`. On Windows PowerShell:

```powershell
$env:HEADLESS="false"; pytest tests/ui/sample_app/test_login.py::TestLogin::test_valid_login_lands_on_home --browser chromium
```

### Slow Motion Mode

Slows every action by N milliseconds — useful for demos or debugging flaky tests:

```bash
SLOW_MO=500 pytest tests/ui/sample_app/test_login.py --browser chromium
```

### Skipping `addopts` From `pytest.ini`

To run without the default HTML/Allure options (e.g., for a quick local check):

```bash
pytest -m smoke --browser chromium --override-ini="addopts=-v --import-mode=importlib"
```

---

## 9. Understanding Reports

Three report types are generated automatically on every run.

### Allure Report (Recommended)

Allure generates a rich interactive report with screenshots, test timelines, and history.

**After a test run:**

```bash
allure serve allure-results/
```

This starts a local web server and opens the report in your browser. For a static export:

```bash
allure generate allure-results/ -o allure-report/ --clean
allure open allure-report/
```

Allure results are written to `allure-results/` (configured in `pytest.ini` via `--alluredir=allure-results`).

### pytest-html Report

A self-contained single HTML file. No server needed — open it directly in a browser.

```
reports/report.html
```

Generated automatically on every run (configured in `pytest.ini` via `--html=reports/report.html --self-contained-html`).

### Playwright Traces

When a test fails, a trace `.zip` is saved. Traces include every action, network request, console log, and screenshot at each step.

**View a trace:**

```bash
playwright show-trace test-results/<test_name>/trace.zip
```

Replace `<test_name>` with the folder name in `test-results/`. Failure videos are saved in the same folder. The whole `test-results/` folder is cleared at the start of each run. The trace viewer opens in your browser.

Traces are saved on failure via `--tracing=retain-on-failure` in `pytest.ini`.

> **Warning:** Traces record everything typed and sent, including passwords. Treat them as confidential when testing with real credentials.

### Failure Screenshots

Full-page screenshots are captured automatically when a test or its setup fails, by the pytest hook in `tests/conftest.py`.

**Location:** `reports/screenshots/`

**Filename format:** `<test_node_id>_<timestamp>.png`

Example: `tests_ui_sample_app_test_login.py_TestLogin_test_valid_login_lands_on_home_20241214_143022.png`

### Report Directory Summary

```
reports/
├── report.html          # pytest-html report (self-contained)
└── screenshots/         # Failure screenshots (auto-captured)
    └── *.png

test-results/            # Playwright traces and videos on failure

allure-results/          # Raw Allure data (serve with `allure serve`)
logs/                    # loguru daily log files
    └── test_run_YYYY-MM-DD.log
```

---

## 10. CI/CD Integration

### GitHub Actions

**Workflow file:** `.github/workflows/playwright-tests.yml`

**Triggers:** Push to `main` or `develop`, and pull requests targeting `main`.

**Jobs:** `ui` runs the UI smoke tests on all three browsers in parallel. `api` runs the API smoke tests once, because they use no browser.

```yaml
strategy:
  fail-fast: false       # All browser jobs run even if one fails
  matrix:
    browser: [chromium, firefox, webkit]
```

`fail-fast: false` ensures you get results for all browsers even if Chromium fails.

**What the workflow does:**

1. Checks out code
2. Sets up Python 3.12 with pip caching
3. Installs Python dependencies from `requirements.txt`
4. Installs the current matrix browser with OS-level dependencies (`--with-deps`)
5. Runs UI smoke tests in headless mode: `pytest -m "smoke and ui" --browser ${{ matrix.browser }}`
6. Uploads Allure results, HTML report, and failure screenshots as artifacts (retained 7 days / 3 days)

**Artifacts produced per browser:**
- `allure-results-{browser}` — Raw Allure data (download and run `allure serve`)
- `pytest-html-{browser}` — Self-contained HTML report
- `failure-artifacts-{browser}` — Screenshots, traces and videos (only uploaded on failure)

**CI environment variables:** Variables in the `env:` block of the Run step override the `.env.dev` values. The `api` job reads its key from the `API_KEY` repository secret.

### Jenkins

**Pipeline file:** `Jenkinsfile`

The pipeline is **parameterized** — every build presents a UI form to choose environment, browser, and marker.

| Parameter | Choices | Default |
|---|---|---|
| `ENV` | dev, staging, prod | dev |
| `BROWSER` | chromium, firefox, webkit | chromium |
| `MARKER` | smoke, regression, ui, api | smoke |

**Pipeline stages:**

1. **Setup** — Creates `.venv`, installs dependencies, installs the selected browser
2. **Run Tests** — Activates venv, runs pytest with the selected parameters, outputs JUnit XML

**Post-build actions:**

- Allure report published via Allure Jenkins plugin
- HTML report published via HTML Publisher plugin
- JUnit results consumed by Jenkins (shows test trend graphs)
- All artifacts archived under `reports/`, `allure-results/` and `test-results/`
- `.venv` is cleaned up on completion

**Triggering a build:**

Navigate to the pipeline in Jenkins and click **Build with Parameters**. Select the desired ENV, BROWSER, and MARKER, then click Build.

---

## 11. Adding Custom Fixtures

### When to Add a Fixture

Add a fixture when you have setup/teardown logic that multiple tests need. Common examples:

- A logged-in browser session shared across tests in a class
- A pre-created test record (user, order, etc.) that tests read but do not create
- An authenticated API client scoped to a session or module

### How to Add a Fixture

**Step 1 — Write the fixture in `fixtures/`**

```python
# fixtures/auth_fixtures.py
import pytest
from playwright.sync_api import Page
from apps.sample_app.pages.login_page import LoginPage
from apps.sample_app.pages.home_page import HomePage


@pytest.fixture(scope="function")
def logged_in_page(page: Page, config) -> Page:
    """Returns a page that is already authenticated on the home screen."""
    login = LoginPage(page, config.base_url)
    login.open().login(config.username, config.password)
    home = HomePage(page)
    home.wait_until_loaded()
    yield page
    # Teardown: nothing needed — the page is discarded after each test
```

**Step 2 — Import it in `tests/conftest.py`**

```python
# tests/conftest.py
# ...keep the existing imports and add:
from fixtures.auth_fixtures import logged_in_page  # noqa: F401
```

The `# noqa: F401` comment suppresses the "imported but unused" linter warning. The imports are side effects — they register the fixtures with pytest.

**Step 3 — Use the fixture in a test**

```python
def test_product_count_on_home(self, logged_in_page, config):
    home = HomePage(logged_in_page)
    count = home.get_product_count()
    assert count == 6
```

### Fixture Scopes

| Scope | Lifetime | Use when |
|---|---|---|
| `function` | One test | Setup is fast; each test needs a clean state |
| `class` | All tests in one class | Moderate setup; tests in the class share state |
| `module` | All tests in one file | Expensive setup shared across a whole test file |
| `session` | Entire test run | Very expensive setup (e.g., OAuth token, DB seed) |

> **Warning:** Session or module-scoped fixtures that mutate shared state will cause test interdependencies. Use these only for read-only setup.

---

## 12. Best Practices & Conventions

### Naming Conventions

| Item | Convention | Example |
|---|---|---|
| Test files | `test_<feature>.py` | `test_login.py` |
| Test classes | `Test<Feature>` | `TestLogin` |
| Test methods | `test_<what>_<expected_outcome>` | `test_invalid_credentials_show_error` |
| Page Object files | `<page_name>_page.py` | `login_page.py` |
| Page Object classes | `<PageName>Page` | `LoginPage` |
| Fixture files | `<domain>_fixtures.py` | `auth_fixtures.py` |
| JSON test data | Descriptive keys | `"valid_user"`, `"locked_user"` |

### Selector Strategy

Prefer selectors in this order:

1. **`data-test` attributes** — Most stable, semantically clear: `[data-test='login-button']`
2. **`id`** — Stable if IDs are meaningful: `#login-button`
3. **`aria` roles and labels** — Accessibility-safe: `role=button[name='Submit']`
4. **CSS classes** — Only if classes are stable and not utility-based
5. **XPath** — Last resort only

```python
# Good — data-test attribute
ERROR_MSG = "[data-test='error']"

# Acceptable — meaningful ID
LOGIN_BTN = "#login-button"

# Avoid — fragile CSS path
BAD_SELECTOR = "div.wrapper > ul > li:nth-child(2) > a"
```

### Test Isolation

Each test must be fully independent:

- Never rely on another test running first
- Never share mutable state between tests through module-level variables
- Use fixtures for setup and teardown — not `setUp`/`tearDown` or test-ordering tricks
- After a test, the browser context is destroyed automatically — no manual cleanup needed

### Page Object Rules

```python
# CORRECT — no assertion in the Page Object
def is_error_visible(self) -> bool:
    return self.is_visible(self.ERROR_MSG)

def get_error_message(self) -> str:
    return self.get_text(self.ERROR_MSG)

# WRONG — assertion in the Page Object
def verify_error_message(self, expected: str) -> None:
    assert self.get_text(self.ERROR_MSG) == expected  # Never do this
```

Return `self` from action methods to allow chaining:

```python
# Enables: login.open().login(username, password)
def open(self) -> "LoginPage":
    self.navigate(self._base_url)
    return self
```

### Never Use `sleep()`

`sleep()` creates brittle, slow tests. Always use Playwright's built-in waits:

```python
# WRONG
import time
time.sleep(3)

# CORRECT — wait for a specific element state
self.wait_for_element("[data-test='success-banner']", state="visible")

# CORRECT — BasePage wraps waits automatically
self.click(self.SUBMIT_BTN)  # waits for visible before clicking
self.fill(self.USERNAME, text)  # waits for visible before filling
self.fill(self.PASSWORD, text, sensitive=True)  # same, but logs *** instead of the text
```

### Keep Tests Short and Focused

Each test should verify one scenario. Break complex flows into smaller, composable tests.

```python
# WRONG — testing too many things in one test
def test_full_purchase_flow(self, page, config):
    # logs in, searches, adds to cart, checks out, confirms order...
    # 60 lines of test body

# CORRECT — focused tests
def test_add_item_increases_cart_count(self, logged_in_page, config):
    home = HomePage(logged_in_page)
    home.add_first_item_to_cart()
    assert home.get_cart_count() == 1
```

### Logging

Use the shared `log` singleton — do not create a new logger:

```python
from utils.logger import log

log.info("Starting checkout flow")
log.debug(f"Cart item count: {count}")
```

Logs are written to the console (INFO+) and to `logs/test_run_YYYY-MM-DD.log` (DEBUG+).

---

## 13. Troubleshooting

### `ModuleNotFoundError: No module named 'config'`

**Cause:** pytest is not being run from the project root, so the Python path does not include the project root.

**Fix:** Always run pytest from the project root directory:

```bash
cd C:\Automation\AutomationFrameworks_AI\Playwright_Python_Framework
pytest -m smoke --browser chromium
```

Do not run pytest from inside `tests/` or any sub-directory.

---

### `TimeoutError` on `page.goto()` or element waits

**Cause:** The page or element is taking longer than the configured `TIMEOUT` to load.

**Fix 1 — Increase timeout for the current run:**

```bash
TIMEOUT=60000 pytest tests/ui/sample_app/test_login.py --browser chromium
```

**Fix 2 — Update the `.env` file for your environment:**

```
# config/.env.dev
TIMEOUT=60000
```

**Fix 3 — Verify the URL is reachable:**

```bash
curl https://www.saucedemo.com
```

---

### `StrictModeViolation: locator resolved to N elements`

**Cause:** A locator in a Page Object matches more than one element. Playwright's strict mode (default) rejects ambiguous locators.

**Fix:** Make the selector more specific:

```python
# WRONG — matches multiple buttons on the page
self.click("button")

# CORRECT — uniquely identifies the element
self.click("[data-test='login-button']")

# Also correct — use .first or .nth() if you intentionally want one of many
self.page.locator(".item-price").first.inner_text()
```

---

### `pytest --html` or `--alluredir` flags unrecognized

**Cause:** These flags are in `addopts` in `pytest.ini` but the corresponding plugins are not installed.

**Fix:** Ensure you installed from `requirements.txt`:

```bash
pip install -r requirements.txt
```

If you need to run pytest without those flags temporarily (e.g., for a quick unit test), override `addopts`:

```bash
pytest tests/unit/ --override-ini="addopts=-v --import-mode=importlib"
```

---

### Tests pass locally but fail in CI

**Cause 1 — Browser runs headed locally but headless in CI.** Some pages behave differently headlessly (viewport, popups).

**Fix:** Run locally with `HEADLESS=true` to reproduce:

```bash
HEADLESS=true pytest tests/ui/sample_app/test_login.py --browser chromium
```

**Cause 2 — Wrong environment selected in CI.** The `ENV` variable was not set, so the CI run hit dev instead of staging (or vice versa).

**Fix:** Verify the `env:` block in your GitHub Actions step or the `environment {}` block in Jenkinsfile has `ENV` set explicitly.

**Cause 3 — Missing browser installation in CI.** The browser was not installed with `--with-deps`.

**Fix:** Confirm the CI workflow uses:

```bash
playwright install --with-deps chromium
```

The `--with-deps` flag installs OS-level system libraries required by the browser on Linux CI runners.

---

### Allure report shows no results

**Cause:** The `allure-results/` directory was not created (run was interrupted or `--alluredir` was overridden).

**Fix:**

```bash
# Confirm results directory exists and has files
ls allure-results/

# Re-run to regenerate
pytest -m smoke --browser chromium

# Then serve
allure serve allure-results/
```

---

### `faker` or other package not found after setup

**Cause:** The virtual environment is not activated.

**Fix:**

```bash
# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# Then verify
pip list | grep faker
```

---

### API tests return `429 Too Many Requests`

**Cause:** The sample API tests target `reqres.in`, a free public API with rate limits. Running the full API suite repeatedly in quick succession (e.g., during development or multiple CI runs) can exhaust the per-IP quota for a window.

**Fix 1 — Use an API key.** Set `API_KEY` to your reqres.in key. It is sent as the `x-api-key` header. In GitHub Actions, add it as the `API_KEY` repository secret.

**Fix 2 — Wait and retry.** The limit resets after a while.

**Fix 3 — Replace reqres.in with your own API target.** For production use, point `API_BASE_URL` at your application's staging API and update the test assertions accordingly. The `reqres.in` target is intentional only as a zero-setup public demo.

This is an external service constraint, not a framework bug. The framework code is correct — the same tests pass cleanly when the rate limit window is not exhausted.

---

*For questions not covered here, check the [Playwright Python docs](https://playwright.dev/python/) and [pytest docs](https://docs.pytest.org/).*
