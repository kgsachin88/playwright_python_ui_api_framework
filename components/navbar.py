from playwright.sync_api import Page
from core.base_page import BasePage


class Navbar(BasePage):
    # The links stay visible while the menu slides shut, so track aria-hidden
    MENU = ".bm-menu-wrap"
    MENU_OPEN = ".bm-menu-wrap[aria-hidden='false']"
    MENU_BTN = "#react-burger-menu-btn"
    CLOSE_BTN = "#react-burger-cross-btn"
    LOGOUT_LINK = "#logout_sidebar_link"
    ALL_ITEMS_LINK = "#inventory_sidebar_link"
    ABOUT_LINK = "#about_sidebar_link"

    def __init__(self, page: Page):
        super().__init__(page)

    def is_menu_open(self) -> bool:
        return self.is_visible(self.MENU_OPEN)

    def open_menu(self) -> None:
        if self.is_menu_open():
            return
        self.click(self.MENU_BTN)
        self.wait_for_element(self.MENU_OPEN)

    def close_menu(self) -> None:
        self.click(self.CLOSE_BTN)
        # Reopening during the closing animation leaves the menu stuck hidden
        self.wait_for_element(self.MENU, state="hidden")

    def logout(self) -> None:
        self.open_menu()
        self.click(self.LOGOUT_LINK)

    def go_to_all_items(self) -> None:
        self.open_menu()
        self.click(self.ALL_ITEMS_LINK)
