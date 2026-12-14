import pytest
from playwright.sync_api import BrowserContext, Page
from config.config import load_config, Config

PAGE_KEY = pytest.StashKey[Page]()


@pytest.fixture(scope="session")
def config() -> Config:
    return load_config()


# The fixtures below extend the pytest-playwright fixtures of the same name.
# Plugin values are merged last so command line flags win over the config.

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict, config: Config) -> dict:
    return {
        "headless": config.headless,
        "slow_mo": config.slow_mo,
        **browser_type_launch_args,
    }


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict, config: Config) -> dict:
    return {
        "viewport": {"width": 1920, "height": 1080},
        "base_url": config.base_url,
        **browser_context_args,
    }


@pytest.fixture
def new_context(new_context, config: Config):
    def _new_context(**kwargs) -> BrowserContext:
        context = new_context(**kwargs)
        context.set_default_timeout(config.timeout)
        return context

    return _new_context


@pytest.fixture
def page(page: Page, request: pytest.FixtureRequest) -> Page:
    # Lets the failure hook find the page even when a later fixture fails in setup
    request.node.stash[PAGE_KEY] = page
    return page
