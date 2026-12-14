import pytest
from config.config import load_config
from utils.logger import log
from utils.screenshot_helper import capture_screenshot
from fixtures.browser_fixtures import (  # noqa: F401
    PAGE_KEY,
    browser_context_args,
    browser_type_launch_args,
    config,
    new_context,
    page,
)
from fixtures.api_fixtures import api_context, auth_token  # noqa: F401

_BROWSERS = ("chromium", "firefox", "webkit")


def pytest_configure(config):  # noqa: F811
    try:
        settings = load_config()
    except (FileNotFoundError, ValueError) as error:
        raise pytest.UsageError(str(error)) from error
    if not config.option.browser:
        if settings.browser not in _BROWSERS:
            raise pytest.UsageError(
                f"BROWSER must be one of {', '.join(_BROWSERS)}, got {settings.browser!r}. "
                "Set it, or pass --browser."
            )
        config.option.browser = [settings.browser]


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
    if rep.when in ("setup", "call") and rep.failed:
        failed_page = item.stash.get(PAGE_KEY, None)
        if failed_page:
            try:
                capture_screenshot(failed_page, item.nodeid)
            except Exception as error:
                log.warning(f"Failure screenshot not saved: {error}")
