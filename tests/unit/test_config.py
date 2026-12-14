import os

import pytest
from config.config import Config, load_config


@pytest.fixture(autouse=True)
def _isolated(clean_env):
    pass


def test_load_config_returns_config_object():
    cfg = load_config()
    assert isinstance(cfg, Config)
    assert cfg.base_url.startswith("http")
    assert cfg.api_base_url.startswith("http")


def test_env_selects_the_matching_file(monkeypatch):
    monkeypatch.setenv("ENV", "staging")
    assert load_config().timeout == 45000


def test_process_variable_overrides_the_file(monkeypatch):
    monkeypatch.setenv("TIMEOUT", "1234")
    assert load_config().timeout == 1234


def test_load_config_does_not_change_the_environment():
    before = dict(os.environ)
    load_config()
    assert dict(os.environ) == before


def test_unknown_env_is_rejected(monkeypatch):
    monkeypatch.setenv("ENV", "stage")
    with pytest.raises(FileNotFoundError, match="stage"):
        load_config()


def test_os_username_is_not_used_as_test_user(monkeypatch):
    monkeypatch.setenv("USERNAME", "os-account")
    assert load_config().username == "standard_user"


@pytest.mark.parametrize("value, expected", [
    ("true", True), ("1", True), ("YES", True), ("on", True), ("", True),
    ("false", False), ("0", False), ("no", False), ("Off", False),
])
def test_headless_values(monkeypatch, value, expected):
    monkeypatch.setenv("HEADLESS", value)
    assert load_config().headless is expected


def test_invalid_headless_is_rejected(monkeypatch):
    monkeypatch.setenv("HEADLESS", "maybe")
    with pytest.raises(ValueError, match="HEADLESS"):
        load_config()


def test_empty_numbers_fall_back_to_the_file(monkeypatch):
    monkeypatch.setenv("SLOW_MO", "")
    monkeypatch.setenv("TIMEOUT", "")
    cfg = load_config()
    assert (cfg.slow_mo, cfg.timeout) == (0, 30000)


def test_secrets_are_hidden_in_repr(monkeypatch):
    monkeypatch.setenv("PASSWORD", "hunter2")
    monkeypatch.setenv("API_KEY", "key-123")
    text = repr(load_config())
    assert "hunter2" not in text
    assert "key-123" not in text
