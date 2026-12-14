import pytest
from playwright.sync_api import APIRequestContext, Playwright
from config.config import Config
from core.base_api_client import BaseApiClient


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


@pytest.fixture(scope="session")
def auth_token(api_context: APIRequestContext, config: Config) -> str:
    client = BaseApiClient(api_context, config.api_base_url)
    response = client.post(
        "/login", data={"email": config.username, "password": config.password}
    )
    BaseApiClient.assert_status(response, 200)
    return response.json()["token"]
