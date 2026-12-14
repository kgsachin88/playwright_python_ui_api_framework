# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Multi-application Playwright + pytest framework (sync API, Python 3.12+) for UI and REST API tests. `FRAMEWORK.md` is the full onboarding guide.

## Commands

Run everything from the project root (logs and reports use relative paths).

```bash
pip install -r requirements.txt
playwright install chromium firefox webkit

pytest -m smoke --browser chromium          # markers: ui, api, smoke, regression
pytest -m smoke --browser chromium -n auto  # parallel (xdist)
pytest tests/unit
pytest "tests/ui/sample_app/test_login.py::TestLogin::test_valid_login_lands_on_home"

# Skip the report/trace/video options set in pytest.ini
pytest tests/unit --override-ini="addopts=--import-mode=importlib"

allure serve allure-results/                          # needs the Allure CLI
```

Environment variables select the environment and launch options. PowerShell: `$env:ENV="staging"; $env:HEADLESS="false"; pytest ...`

No linter or formatter is configured.

## Architecture

- **Shared engine** (`core/`, `components/`, `fixtures/`, `utils/`, `config/`) must stay app-agnostic. **Per-app code** lives in `apps/<app>/pages/`, `apps/<app>/test_data/*.json`, `tests/ui/<app>/` and `tests/api/<app>/`. Adding an app should need no engine changes.
- **Page Objects and components** extend `core/base_page.py:BasePage`, whose methods take selector *strings* (class-level constants), not `Locator` objects, and handle waiting and logging.
- **API tests** wrap the session-scoped `api_context` fixture in `BaseApiClient(api_context, config.api_base_url)`.
- **Fixtures** are registered only by being imported in `tests/conftest.py` (with `# noqa: F401`); a new one in `fixtures/` is invisible until added there. `config`, `browser_type_launch_args` and `browser_context_args` along with `new_context` and `page` extend the pytest-playwright fixtures of the same name. Keep requesting the parent fixture and merging its values last, or CLI flags and video recording silently stop working.
- **Config**: `load_config()` reads `config/.env.{ENV}` (default `dev`) without changing `os.environ`. Non-empty process variables win over the file, and an unknown `ENV` or invalid value stops the run. `pytest_configure` in `tests/conftest.py` applies `BROWSER` when `--browser` is absent.
- **Failure screenshots** come from the `pytest_runtest_makereport` hook in `tests/conftest.py` (setup and call failures) and go to `reports/screenshots/`. Traces and videos go to `test-results/`, which is cleared on every run.
- **Framework tests** in `tests/unit/` use a local stub API (`stub_api_url`) and `run_inner`, which runs test source in a separate pytest process to exercise the real fixtures and hooks.

The sample app targets live public sites: saucedemo.com (UI) and reqres.in (API).

## Conventions

- No assertions in Page Objects: they return data, tests assert.
- No raw Playwright calls in tests: go through Page Objects or `BaseApiClient`.
- Never `sleep()`; use the `BasePage` waits.
- Selector preference: `data-test` attribute, then id, ARIA role/label, stable CSS class, XPath last.
- Navigation methods such as `open()` return `self` for chaining.
- Log through `from utils.logger import log`. Use `fill(..., sensitive=True)` for secrets; `BaseApiClient` masks secret-looking JSON keys.

## Known gotchas

- **Use `APP_USERNAME`, never `USERNAME`.** Windows sets `USERNAME` to the OS account.
- **Keep `--import-mode=importlib`** when overriding `addopts`. Without it, test files with the same name in different apps fail collection.
- **Don't pass `/path` directly to `api_context`.** The leading slash drops the `/api` part of the base URL; `BaseApiClient` builds absolute URLs to avoid this.
- **A `429` from reqres.in is rate limiting, not a regression.** Set `API_KEY` to send an `x-api-key` header.
- **`BasePage.is_visible` does not wait.** To check for something that appears after an action, read it with `get_text` or call `wait_for_element` first.
- **`DataTable` reads wait for a first row.** Pass `allow_empty=True` for tables that may be empty.
- **Traces contain typed passwords**; log masking does not cover them.

## CI

GitHub Actions (`.github/workflows/playwright-tests.yml`) runs UI smoke tests on a three-browser matrix and API smoke tests once, using the `API_KEY` repository secret. The `Jenkinsfile` is parameterised by `ENV`, `BROWSER` and `MARKER`.
