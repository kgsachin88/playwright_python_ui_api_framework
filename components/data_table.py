from typing import List
from playwright.sync_api import Locator, Page
from core.base_page import BasePage


class DataTable(BasePage):
    """
    Generic table component. Pass the CSS selector for the <table> element.

    Row and column numbers start at 1; rows are counted across the whole table.
    Reads wait for the first row. Pass allow_empty=True when the table may
    legitimately have none.
    """
    def __init__(self, page: Page, table_selector: str):
        super().__init__(page)
        self._table = table_selector

    def _rows(self, allow_empty: bool = False) -> Locator:
        self.wait_for_element(self._table)
        rows = self.page.locator(f"{self._table} tbody tr")
        if not allow_empty:
            rows.first.wait_for(state="visible")
        return rows

    def get_row_count(self, allow_empty: bool = False) -> int:
        return self._rows(allow_empty).count()

    def get_cell_text(self, row: int, col: int) -> str:
        return self._rows().nth(row - 1).locator(f"td:nth-child({col})").inner_text()

    def get_column_values(self, col: int, allow_empty: bool = False) -> List[str]:
        cells = self._rows(allow_empty).locator(f"td:nth-child({col})")
        return [cells.nth(i).inner_text() for i in range(cells.count())]

    def get_headers(self) -> List[str]:
        headers = self.page.locator(f"{self._table} thead th")
        headers.first.wait_for(state="visible")
        return [headers.nth(i).inner_text() for i in range(headers.count())]

    def find_row_with_text(self, text: str, allow_empty: bool = False) -> int:
        rows = self._rows(allow_empty)
        for i in range(rows.count()):
            if text in rows.nth(i).inner_text():
                return i + 1
        return -1
