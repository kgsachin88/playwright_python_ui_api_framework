import pytest
from components.data_table import DataTable

pytestmark = pytest.mark.ui

TWO_BODIES = """<table id='t'><thead><tr><th>Name</th></tr></thead>
<tbody><tr><td>a</td></tr><tr><td>b</td></tr></tbody>
<tbody><tr><td>c</td></tr></tbody></table>"""

LATE_ROWS = """<table id='t'><thead></thead><tbody></tbody></table><script>
setTimeout(() => {
  document.querySelector('thead').innerHTML = '<tr><th>Name</th></tr>';
  document.querySelector('tbody').innerHTML = '<tr><td>a</td></tr><tr><td>b</td></tr>';
}, 400)</script>"""


def test_found_row_number_works_with_get_cell_text(page):
    page.set_content(TWO_BODIES)
    table = DataTable(page, "#t")
    row = table.find_row_with_text("c")
    assert row == 3
    assert table.get_cell_text(row, 1) == "c"
    assert table.get_cell_text(1, 1) == "a"


@pytest.mark.parametrize("read, expected", [
    (lambda t: t.get_row_count(), 2),
    (lambda t: t.get_column_values(1), ["a", "b"]),
    (lambda t: t.get_headers(), ["Name"]),
    (lambda t: t.find_row_with_text("b"), 2),
], ids=["count", "column", "headers", "find"])
def test_reads_wait_for_content(page, read, expected):
    page.set_content(LATE_ROWS)
    assert read(DataTable(page, "#t")) == expected


def test_empty_table_can_be_read_when_allowed(page):
    page.set_content("<table id='t'><thead><tr><th>Name</th></tr></thead><tbody></tbody></table>")
    table = DataTable(page, "#t")
    assert table.get_row_count(allow_empty=True) == 0
    assert table.get_column_values(1, allow_empty=True) == []
    assert table.find_row_with_text("x", allow_empty=True) == -1
