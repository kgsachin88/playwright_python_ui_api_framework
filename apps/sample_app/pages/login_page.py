from playwright.sync_api import Page
from core.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = "#user-name"
    PASSWORD = "#password"
    LOGIN_BTN = "#login-button"
    ERROR_MSG = "[data-test='error']"

    def __init__(self, page: Page, base_url: str):
        super().__init__(page)
        self._base_url = base_url

    def open(self) -> "LoginPage":
        self.navigate(self._base_url)
        return self

    def login(self, username: str, password: str) -> None:
        self.fill(self.USERNAME, username)
        self.fill(self.PASSWORD, password, sensitive=True)
        self.click(self.LOGIN_BTN)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MSG)

    def is_error_visible(self) -> bool:
        return self.is_visible(self.ERROR_MSG)
