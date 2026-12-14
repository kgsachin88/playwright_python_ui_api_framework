import json
from typing import Any
from playwright.sync_api import APIRequestContext, APIResponse
from utils.logger import log


_SECRET_WORDS = ("password", "token", "secret", "apikey", "authorization")


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "***" if _is_secret(key) else _redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


def _is_secret(key: Any) -> bool:
    normalized = str(key).lower().replace("_", "").replace("-", "")
    return any(word in normalized for word in _SECRET_WORDS)


class BaseApiClient:
    def __init__(self, api_context: APIRequestContext, base_url: str):
        self.api_context = api_context
        self.base_url = base_url.rstrip("/")

    def _url(self, endpoint: str) -> str:
        return f"{self.base_url}/{endpoint.lstrip('/')}"

    def _log_request(self, method: str, url: str, data: Any = None) -> None:
        log.info(f"[API] {method} {url}")
        if data is not None:
            log.debug(f"[API] Body: {json.dumps(_redact(data), indent=2)}")

    def _log_response(self, response: APIResponse) -> None:
        log.info(f"[API] ← {response.status} {response.url}")
        try:
            log.debug(f"[API] Response: {json.dumps(_redact(response.json()), indent=2)}")
        except Exception:
            log.debug(f"[API] Response: {response.text()}")

    def get(self, endpoint: str, params: dict = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("GET", url)
        response = self.api_context.get(url, params=params)
        self._log_response(response)
        return response

    def post(self, endpoint: str, data: Any = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("POST", url, data)
        response = self.api_context.post(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(data) if data is not None else None,
        )
        self._log_response(response)
        return response

    def put(self, endpoint: str, data: Any = None) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("PUT", url, data)
        response = self.api_context.put(
            url,
            headers={"Content-Type": "application/json"},
            data=json.dumps(data) if data is not None else None,
        )
        self._log_response(response)
        return response

    def delete(self, endpoint: str) -> APIResponse:
        url = self._url(endpoint)
        self._log_request("DELETE", url)
        response = self.api_context.delete(url)
        self._log_response(response)
        return response

    @staticmethod
    def assert_status(response: APIResponse, expected: int) -> None:
        actual = response.status
        assert actual == expected, (
            f"Expected status {expected}, got {actual}. URL: {response.url}"
        )
