from typing import List
from playwright.sync_api import Page
from core.base_page import BasePage


class HomePage(BasePage):
    INVENTORY = "[data-test='inventory-container']"
    ITEM_NAME = ".inventory_item_name"
    ITEM_PRICE = ".inventory_item_price"
    SORT_DROPDOWN = "[data-test='product-sort-container']"
    CART_BADGE = ".shopping_cart_badge"
    ADD_TO_CART_BTNS = "[data-test^='add-to-cart']"
    CART_LINK = ".shopping_cart_link"

    def __init__(self, page: Page):
        super().__init__(page)

    def wait_until_loaded(self) -> None:
        self.wait_for_element(self.INVENTORY, state="visible")

    def is_loaded(self) -> bool:
        self.wait_until_loaded()
        return self.is_visible(self.INVENTORY)

    def get_product_names(self) -> List[str]:
        self.wait_until_loaded()
        return self.get_all_texts(self.ITEM_NAME)

    def get_product_prices(self) -> List[str]:
        self.wait_until_loaded()
        return self.get_all_texts(self.ITEM_PRICE)

    def get_product_count(self) -> int:
        self.wait_until_loaded()
        return self.page.locator(self.ITEM_NAME).count()

    def sort_by(self, option: str) -> None:
        self.wait_until_loaded()
        self.select_option(self.SORT_DROPDOWN, option)

    def add_first_item_to_cart(self) -> None:
        self.page.locator(self.ADD_TO_CART_BTNS).first.click()
        self.wait_for_element(self.CART_BADGE)

    def get_cart_count(self) -> int:
        if self.is_visible(self.CART_BADGE):
            return int(self.get_text(self.CART_BADGE))
        return 0

    def go_to_cart(self) -> None:
        self.click(self.CART_LINK)
