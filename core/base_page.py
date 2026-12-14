from playwright.sync_api import Page
from typing import List, Optional
from utils.logger import log


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self._name = self.__class__.__name__

    def navigate(self, url: str) -> None:
        log.info(f"[{self._name}] Navigate → {url}")
        self.page.goto(url, wait_until="load")

    def click(self, locator: str) -> None:
        log.info(f"[{self._name}] Click → {locator}")
        self.page.locator(locator).wait_for(state="visible")
        self.page.locator(locator).click()

    def fill(self, locator: str, text: str, sensitive: bool = False) -> None:
        shown = "***" if sensitive else text
        log.info(f"[{self._name}] Fill '{locator}' = '{shown}'")
        self.page.locator(locator).wait_for(state="visible")
        self.page.locator(locator).clear()
        self.page.locator(locator).fill(text)

    def get_text(self, locator: str) -> str:
        self.page.locator(locator).first.wait_for(state="visible")
        text = self.page.locator(locator).first.inner_text()
        log.debug(f"[{self._name}] Text from '{locator}': {text}")
        return text

    def get_all_texts(self, locator: str) -> List[str]:
        elements = self.page.locator(locator)
        return [elements.nth(i).inner_text() for i in range(elements.count())]

    def is_visible(self, locator: str) -> bool:
        return self.page.locator(locator).first.is_visible()

    def wait_for_element(
        self, locator: str, state: str = "visible", timeout: Optional[int] = None
    ) -> None:
        # timeout=None uses the context default, which comes from TIMEOUT
        log.debug(f"[{self._name}] Wait for '{locator}' → {state}")
        self.page.locator(locator).wait_for(state=state, timeout=timeout)

    def select_option(self, locator: str, value: str) -> None:
        log.info(f"[{self._name}] Select '{value}' in '{locator}'")
        self.page.locator(locator).wait_for(state="visible")
        self.page.locator(locator).select_option(value)

    def upload_file(self, locator: str, file_path: str) -> None:
        log.info(f"[{self._name}] Upload '{file_path}' to '{locator}'")
        self.page.locator(locator).set_input_files(file_path)

    def get_title(self) -> str:
        return self.page.title()

    def get_url(self) -> str:
        return self.page.url

    def scroll_to_element(self, locator: str) -> None:
        self.page.locator(locator).scroll_into_view_if_needed()

    def hover(self, locator: str) -> None:
        log.info(f"[{self._name}] Hover → {locator}")
        self.page.locator(locator).hover()

    def press_key(self, locator: str, key: str) -> None:
        log.info(f"[{self._name}] Press '{key}' on '{locator}'")
        self.page.locator(locator).press(key)
