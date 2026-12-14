"""Runs the real fixtures and hooks in a separate pytest process."""
import pytest


def _assert_passed(result):
    assert result.returncode == 0, result.stdout + result.stderr


def test_screenshot_is_taken_when_setup_fails(run_inner, tmp_path):
    run_inner("""
import pytest
@pytest.fixture(autouse=True)
def broken(page):
    page.set_content("<p>hi</p>")
    raise RuntimeError("setup broke")
def test_x():
    pass
""")
    shots = list((tmp_path / "reports/screenshots").glob("*.png"))
    assert len(shots) == 1


def test_failed_screenshot_is_reported(run_inner):
    result = run_inner("""
def test_x(page, monkeypatch):
    def boom(**kwargs):
        raise OSError("disk full")
    page.screenshot = boom
    assert False
""")
    assert "Failure screenshot not saved: disk full" in result.stdout


def test_video_is_kept_on_failure(run_inner, tmp_path):
    run_inner(
        "def test_x(page):\n    page.set_content('<p>hi</p>')\n    assert False\n",
        "--video=retain-on-failure",
    )
    assert list((tmp_path / "test-results").rglob("*.webm"))


def test_timeout_setting_is_applied(run_inner):
    _assert_passed(run_inner("""
import pytest
from core.base_page import BasePage
def test_x(page):
    with pytest.raises(Exception, match="Timeout 300ms"):
        page.locator("#missing").click()
    with pytest.raises(Exception, match="Timeout 300ms"):
        BasePage(page).wait_for_element("#missing")
""", TIMEOUT="300"))


def test_command_line_flags_win_over_config(run_inner):
    _assert_passed(run_inner("""
def test_x(browser_type_launch_args, browser_context_args, playwright):
    assert browser_type_launch_args["headless"] is False
    assert browser_type_launch_args["slow_mo"] == 7
    assert browser_type_launch_args["channel"] == "msedge"
    assert browser_context_args["viewport"] == playwright.devices["iPhone 13"]["viewport"]
""", "--headed", "--slowmo=7", "--browser-channel=msedge", "--device=iPhone 13", HEADLESS="true"))


def test_config_supplies_launch_defaults(run_inner):
    _assert_passed(run_inner("""
def test_x(browser_type_launch_args, browser_context_args):
    assert browser_type_launch_args == {"headless": False, "slow_mo": 5}
    assert browser_context_args["viewport"] == {"width": 1920, "height": 1080}
    assert browser_context_args["base_url"].startswith("http")
""", HEADLESS="false", SLOW_MO="5"))


COLLECT = "def test_x(page):\n    pass\n"


def test_browser_variable_selects_the_browser(run_inner):
    result = run_inner(COLLECT, "--collect-only", "-q", BROWSER="firefox")
    assert "test_x[firefox]" in result.stdout


def test_browser_flag_wins_over_variable(run_inner):
    result = run_inner(COLLECT, "--collect-only", "-q", "--browser=webkit", BROWSER="firefox")
    assert "test_x[webkit]" in result.stdout
    assert "firefox" not in result.stdout


@pytest.mark.parametrize("env", [{"BROWSER": "netscape"}, {"ENV": "stage"}])
def test_bad_setting_stops_the_run(run_inner, env):
    result = run_inner(COLLECT, "--collect-only", **env)
    assert result.returncode == 4
    assert next(iter(env.values())) in result.stderr


AUTH = "def test_x(auth_token):\n    assert auth_token == 'stub-token'\n"


def test_auth_token_is_returned(run_inner, stub_api_url):
    _assert_passed(run_inner(AUTH, API_BASE_URL=stub_api_url, APP_USERNAME="qa", PASSWORD='p"w\\d'))


def test_auth_token_fails_clearly_on_bad_login(run_inner, stub_api_url):
    result = run_inner(AUTH, API_BASE_URL=stub_api_url, APP_USERNAME="qa", PASSWORD="wrong")
    assert "Expected status 200, got 401" in result.stdout
    assert "1 error" in result.stdout


def test_api_key_is_sent_when_configured(run_inner, stub_api_url):
    _assert_passed(run_inner("""
def test_x(api_context, config):
    headers = api_context.get(config.api_base_url + "/headers").json()
    assert headers["x-api-key"] == "key-123"
""", API_BASE_URL=stub_api_url, API_KEY="key-123"))
