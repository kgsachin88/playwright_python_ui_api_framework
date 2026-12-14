from dataclasses import dataclass, field
from pathlib import Path
import os
from dotenv import dotenv_values

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


@dataclass
class Config:
    base_url: str
    api_base_url: str
    browser: str
    headless: bool
    timeout: int
    username: str
    # Secrets are left out of repr so pytest failure output cannot leak them
    password: str = field(repr=False)
    slow_mo: int
    api_key: str = field(repr=False)


def _parse_bool(name: str, value: str) -> bool:
    lowered = value.lower()
    if lowered in _TRUE:
        return True
    if lowered in _FALSE:
        return False
    raise ValueError(f"{name} must be true or false, got {value!r}")


def _parse_int(name: str, value: str) -> int:
    try:
        return int(value)
    except ValueError:
        raise ValueError(f"{name} must be a whole number, got {value!r}") from None


def load_config() -> Config:
    env = os.getenv("ENV") or "dev"
    env_file = Path(__file__).parent / f".env.{env}"
    if not env_file.is_file():
        raise FileNotFoundError(f"ENV={env!r} has no config file: {env_file}")
    file_values = dotenv_values(env_file)

    def get(name: str, default: str) -> str:
        # Process variables win over the file; empty values count as unset
        return os.getenv(name) or file_values.get(name) or default

    return Config(
        base_url=get("BASE_URL", "https://www.saucedemo.com"),
        api_base_url=get("API_BASE_URL", "https://reqres.in/api"),
        browser=get("BROWSER", "chromium"),
        headless=_parse_bool("HEADLESS", get("HEADLESS", "true")),
        timeout=_parse_int("TIMEOUT", get("TIMEOUT", "30000")),
        # Not USERNAME: Windows already sets that to the OS account
        username=get("APP_USERNAME", "standard_user"),
        password=get("PASSWORD", "secret_sauce"),
        slow_mo=_parse_int("SLOW_MO", get("SLOW_MO", "0")),
        api_key=get("API_KEY", ""),
    )
