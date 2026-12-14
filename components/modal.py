from playwright.sync_api import Page
from core.base_page import BasePage


class Modal(BasePage):
    """
    Generic modal component. Pass locator overrides for app-specific modals.
    Default selectors follow data-test attribute convention.
    """
    def __init__(
        self,
        page: Page,
        container: str = "[data-test='modal']",
        close_btn: str = "[data-test='modal-close']",
        confirm_btn: str = "[data-test='modal-confirm']",
        title: str = "[data-test='modal-title']",
    ):
        super().__init__(page)
        self._container = container
        self._close = close_btn
        self._confirm = confirm_btn
        self._title = title

    def is_open(self) -> bool:
        return self.is_visible(self._container)

    def get_title(self) -> str:
        return self.get_text(self._title)

    def close(self) -> None:
        self.click(self._close)

    def confirm(self) -> None:
        self.click(self._confirm)
