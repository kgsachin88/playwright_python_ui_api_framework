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
@pytest.mark.regression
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

        assert "locked out" in login.get_error_message().lower()

    def test_invalid_credentials_show_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login(
            _DATA["invalid_user"]["username"],
            _DATA["invalid_user"]["password"],
        )

        assert "do not match" in login.get_error_message().lower()

    def test_empty_username_shows_error(self, page, config):
        login = LoginPage(page, config.base_url)

        login.open().login("", "secret_sauce")

        assert "Username is required" in login.get_error_message()
