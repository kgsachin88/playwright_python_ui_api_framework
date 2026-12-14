# Playwright Python Automation Framework — Design Spec

**Date:** 2026-12-14  
**Status:** Approved

---

## 1. Goals

Build a reusable, industry-standard Playwright Python test automation framework that:

- Works across multiple applications and projects with minimal per-app setup
- Supports UI (SPA, MPA) and API testing from a single framework
- Provides rich test reporting out of the box (Allure, Playwright HTML, pytest-html)
- Runs in CI/CD via GitHub Actions and Jenkins
- Is easy for new team members to onboard with detailed documentation

---

## 2. Architecture

The framework uses a **Layered Architecture with Plugin-style App Modules**. A generic, app-agnostic core sits at the bottom. Each application under test adds its own Page Objects and test data inside `apps/<app_name>/` without touching the core.

```
Playwright_Python_Framework/
├── apps/                        # One folder per application under test
│   └── sample_app/
│       ├── pages/               # Page Object classes (extend core/base_page.py)
│       │   ├── __init__.py
│       │   ├── login_page.py
│       │   └── home_page.py
│       └── test_data/           # App-specific JSON test data
│           └── users.json
├── core/
│   ├── __init__.py
│   ├── base_page.py             # Abstract base: wrapped Playwright actions + logging
│   ├── base_api_client.py       # Base HTTP client using Playwright APIRequestContext
│   └── browser_manager.py       # Browser/context/page lifecycle helpers
├── components/                  # Reusable cross-app UI components
│   ├── __init__.py
│   ├── navbar.py
│   ├── modal.py
│   └── data_table.py
├── fixtures/
│   ├── __init__.py
│   ├── browser_fixtures.py      # pytest fixtures: browser, context, page (all scopes)
│   └── api_fixtures.py          # pytest fixtures: APIRequestContext, auth tokens
├── utils/
│   ├── __init__.py
│   ├── logger.py                # Structured logging via loguru
│   ├── screenshot_helper.py     # Auto-capture screenshot + trace on failure
│   └── data_generator.py        # Faker-based dynamic test data factory
├── config/
│   ├── __init__.py
│   ├── config.py                # Loads .env, exposes typed Config dataclass
│   ├── .env.dev
│   ├── .env.staging
│   └── .env.prod
├── tests/
│   ├── conftest.py              # Root conftest: imports and wires all fixtures
│   ├── ui/
│   │   ├── conftest.py
│   │   └── sample_app/
│   │       └── test_login.py
│   └── api/
│       ├── conftest.py
│       └── sample_app/
│           └── test_auth_api.py
├── .github/
│   └── workflows/
│       └── playwright-tests.yml
├── Jenkinsfile
├── pytest.ini
├── requirements.txt
├── .gitignore
└── FRAMEWORK.md                 # Full onboarding and usage documentation
```

---

## 3. Core Components

### 3.1 BasePage (`core/base_page.py`)

Abstract base class all Page Objects must inherit from. Wraps every Playwright action with:
- Automatic smart waits (`wait_for_load_state`, `wait_for_selector`)
- Structured logging of every action (page name + action + locator)
- Screenshot capture on assertion failure via pytest hook

Key methods: `navigate(url)`, `click(locator)`, `fill(locator, text)`, `get_text(locator)`, `is_visible(locator)`, `wait_for_element(locator)`, `select_option(locator, value)`, `upload_file(locator, path)`.

### 3.2 BaseApiClient (`core/base_api_client.py`)

Wraps Playwright's `APIRequestContext`. Every request automatically:
- Logs method, URL, request body
- Logs response status and body
- Provides `assert_status(expected_code)` helper

Key methods: `get(endpoint, params)`, `post(endpoint, data)`, `put(endpoint, data)`, `delete(endpoint)`, `assert_status(response, code)`.

### 3.3 BrowserManager (`core/browser_manager.py`)

Centralizes browser/context/page creation. Reads from `config.py` to decide which browser, headless mode, viewport, slow_mo, and trace recording. Used by fixtures — not called directly in tests.

### 3.4 Config (`config/config.py`)

Reads the active `.env.<environment>` file (selected via `ENV` env var, default `dev`). Exposes a `Config` dataclass with typed attributes: `base_url`, `api_base_url`, `browser`, `headless`, `timeout`, `username`, `password`.

---

## 4. Fixtures

All fixtures defined in `fixtures/` and imported into `tests/conftest.py`.

| Fixture | Scope | Purpose |
|---|---|---|
| `browser` | session | Launches browser once per test session |
| `browser_context` | function | Fresh isolated context per test |
| `page` | function | New page per test, closes after |
| `api_context` | function | Playwright APIRequestContext per test |
| `auth_token` | session | Fetches and caches auth token for API tests |
| `config` | session | Loaded Config object |

---

## 5. Test Design Rules

- Tests NEVER import Playwright directly — always go through Page Objects or ApiClient
- Page Objects NEVER contain assertions — assertions live only in test files
- One `conftest.py` at root wires everything; app-level `conftest.py` can add app-specific fixtures
- Markers: `@pytest.mark.ui`, `@pytest.mark.api`, `@pytest.mark.smoke`, `@pytest.mark.regression`
- Browser selection via `--browser chromium|firefox|webkit` pytest CLI flag (default: chromium)
- Parallel execution via `pytest-xdist`: `pytest -n auto`

---

## 6. Reporting

Three reporters run simultaneously via `pytest.ini` `addopts`:

| Reporter | Output | Use case |
|---|---|---|
| `allure-pytest` | `allure-results/` → HTML via `allure serve` | Full QA dashboard with history |
| `playwright` built-in | `playwright-report/` | Trace viewer, video replay on failure |
| `pytest-html` | `reports/report.html` | Lightweight shareable HTML |

Screenshots and traces are captured on every failure via a pytest `hookimpl` in `conftest.py`.

---

## 7. Configuration Management

Environment is selected at runtime:
```bash
ENV=staging pytest tests/
```

`.env.staging` is loaded by `python-dotenv`, values exposed via `Config`. Secrets (passwords, tokens) are injected as CI environment variables and never committed to source control.

---

## 8. CI/CD

### GitHub Actions (`.github/workflows/playwright-tests.yml`)
- Triggers on push to `main` and all PRs
- Matrix strategy for Chromium/Firefox/WebKit in parallel
- Uploads Allure results and pytest-html report as artifacts
- Installs browsers via `playwright install --with-deps`

### Jenkins (`Jenkinsfile`)
- Declarative pipeline with `python venv` setup stage
- Parallel stages per browser
- Post-always step archives reports and allure results
- `allure` Jenkins plugin integration for report publishing

---

## 9. Tools & Dependencies

| Tool | Version | Purpose |
|---|---|---|
| `playwright` | latest | Browser automation engine |
| `pytest` | >=8.0 | Test runner |
| `pytest-playwright` | latest | Playwright pytest integration + fixtures |
| `allure-pytest` | latest | Allure test reporting |
| `pytest-html` | latest | HTML test report |
| `pytest-xdist` | latest | Parallel test execution |
| `python-dotenv` | latest | .env file loading |
| `loguru` | latest | Structured logging |
| `faker` | latest | Dynamic test data generation |
| `requests` | latest | Optional companion HTTP client |
| `pytest-ordering` | latest | Control test execution order |

---

## 10. FRAMEWORK.md Contents (Onboarding Guide)

The `FRAMEWORK.md` will cover:

1. **Framework Overview** — architecture diagram, design philosophy, what makes it reusable
2. **Prerequisites & Setup** — Python version, venv, `pip install -r requirements.txt`, `playwright install`
3. **Project Structure Walkthrough** — every folder explained with its role and when to use it
4. **Adding a New Application** — step-by-step: create `apps/<name>/pages/`, write Page Objects, add test data
5. **Writing Your First UI Test** — annotated example from scratch
6. **Writing Your First API Test** — annotated example from scratch
7. **Configuration & Environments** — how `.env` files work, how to add a new environment
8. **Running Tests** — all CLI examples (single test, suite, browser, env, parallel, smoke only)
9. **Understanding Reports** — how to read Allure, playwright trace viewer, pytest-html
10. **CI/CD Integration** — how GitHub Actions and Jenkins pipelines work
11. **Adding Custom Fixtures** — how to extend conftest
12. **Best Practices & Conventions** — naming, assertions, test isolation rules
13. **Troubleshooting** — common errors and fixes

---

## 11. Out of Scope

- Mobile native app testing (Appium)
- Performance/load testing
- Database assertions (can be added as a utility layer later)
- Authentication via OAuth flows (covered via API token fixture)
