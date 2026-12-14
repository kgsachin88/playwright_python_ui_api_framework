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
@pytest.mark.regression
class TestHomePage:
    def test_home_shows_six_products(self, logged_in):
        assert logged_in.get_product_count() == 6

    def test_add_item_updates_cart_badge(self, logged_in):
        logged_in.add_first_item_to_cart()
        assert logged_in.get_cart_count() == 1

    def test_sort_by_price_low_to_high(self, logged_in):
        logged_in.sort_by("lohi")
        prices = logged_in.get_product_prices()
        assert len(prices) == 6
        numeric = [float(p.replace("$", "")) for p in prices]
        assert numeric == sorted(numeric), "Products should be sorted low → high"

    def test_sort_by_name_a_to_z(self, logged_in):
        # A → Z is the default order, so reverse it first to prove sorting works
        logged_in.sort_by("za")
        names = logged_in.get_product_names()
        assert len(names) == 6
        assert names == sorted(names, reverse=True), "Products should be sorted Z → A"

        logged_in.sort_by("az")
        names = logged_in.get_product_names()
        assert len(names) == 6
        assert names == sorted(names), "Products should be sorted A → Z"
