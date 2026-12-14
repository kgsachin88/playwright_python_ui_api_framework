import json
import pytest
from pathlib import Path
from apps.sample_app.pages.login_page import LoginPage
from components.navbar import Navbar

_DATA = json.loads(
    (Path(__file__).parents[3] / "apps/sample_app/test_data/users.json").read_text()
)


@pytest.fixture
def navbar(page, config):
    login = LoginPage(page, config.base_url)
    login.open().login(
        _DATA["valid_user"]["username"],
        _DATA["valid_user"]["password"],
    )
    return Navbar(page)


@pytest.mark.ui
@pytest.mark.regression
class TestNavbar:
    def test_logout_works_when_menu_is_already_open(self, navbar, config):
        navbar.open_menu()
        navbar.logout()
        assert navbar.get_url().rstrip("/") == config.base_url.rstrip("/")

    def test_menu_can_be_reopened_after_closing(self, navbar):
        navbar.open_menu()
        navbar.close_menu()
        assert not navbar.is_menu_open()
        navbar.open_menu()
        assert navbar.is_menu_open()
