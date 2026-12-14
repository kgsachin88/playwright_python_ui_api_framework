import pytest
from apps.sample_app.pages.login_page import LoginPage
from core.base_page import BasePage


@pytest.mark.ui
def test_base_page_navigate(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    assert "example" in base.get_url()


@pytest.mark.ui
def test_base_page_get_title(page):
    base = BasePage(page)
    base.navigate("https://example.com")
    title = base.get_title()
    assert isinstance(title, str)
    assert len(title) > 0


@pytest.mark.ui
def test_base_page_is_visible(page):
    page.set_content("<html><body><p id='msg'>Hello</p></body></html>")
    base = BasePage(page)
    assert base.is_visible("#msg")


@pytest.mark.ui
def test_base_page_get_text(page):
    page.set_content("<html><body><p id='msg'>Example Domain</p></body></html>")
    base = BasePage(page)
    text = base.get_text("#msg")
    assert "Example" in text


@pytest.mark.ui
def test_fill_hides_sensitive_text_in_logs(page, log_text):
    page.set_content("<input id='plain'><input id='secret'>")
    base = BasePage(page)
    base.fill("#plain", "visible-text")
    base.fill("#secret", "hunter2", sensitive=True)
    assert page.locator("#secret").input_value() == "hunter2"
    assert "visible-text" in log_text()
    assert "hunter2" not in log_text()


@pytest.mark.ui
def test_login_page_does_not_log_the_password(page, log_text):
    page.set_content("<input id='user-name'><input id='password'><button id='login-button'>")
    LoginPage(page, "").login("qa", "hunter2")
    assert "hunter2" not in log_text()
