import pytest
from core.base_api_client import BaseApiClient

pytestmark = pytest.mark.api


@pytest.fixture
def client(api_context, stub_api_url):
    return BaseApiClient(api_context, stub_api_url)


def test_get_returns_response(client):
    assert client.get("/users", params={"page": 1}).status == 200


def test_post_sends_json_body(client):
    response = client.post("/users", data={"name": "Test"})
    assert response.status == 201
    assert response.json()["raw"] == '{"name": "Test"}'


@pytest.mark.parametrize("method", ["post", "put"])
@pytest.mark.parametrize("data, sent", [({}, "{}"), ([], "[]"), (None, "")])
def test_empty_body_is_sent_as_given(client, method, data, sent):
    assert getattr(client, method)("/users", data=data).json()["raw"] == sent


def test_assert_status_passes_on_match(client):
    BaseApiClient.assert_status(client.get("/users"), 200)


def test_assert_status_raises_on_mismatch(client):
    response = client.get("/missing")
    with pytest.raises(AssertionError, match="Expected status 200, got 404"):
        BaseApiClient.assert_status(response, 200)


def test_secrets_are_redacted_in_logs(client, log_text):
    client.post("/login", data={"email": "qa", "password": 'p"w\\d'})
    client.post("/users", data={"items": [{"API_Key": "nested-secret"}], "name": "Visible"})
    text = log_text()
    assert "Visible" in text
    assert "stub-token" not in text
    assert "w\\\\d" not in text
    # /users echoes the request as a string, so check only the request log line
    assert "nested-secret" not in text.split("[API] ←")[1]
