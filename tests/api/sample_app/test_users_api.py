import pytest
from core.base_api_client import BaseApiClient


@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.regression
class TestUsersApi:
    def test_list_users_returns_200(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users", params={"page": 1})
        BaseApiClient.assert_status(response, 200)
        body = response.json()
        assert "data" in body
        assert len(body["data"]) > 0

    def test_get_single_user_returns_correct_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users/2")
        BaseApiClient.assert_status(response, 200)
        assert response.json()["data"]["id"] == 2

    def test_get_nonexistent_user_returns_404(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.get("/users/9999")
        BaseApiClient.assert_status(response, 404)

    def test_create_user_returns_201_with_id(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.post("/users", data={"name": "Jane QA", "job": "Automation Engineer"})
        BaseApiClient.assert_status(response, 201)
        body = response.json()
        assert body["name"] == "Jane QA"
        assert "id" in body

    def test_update_user_returns_200(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.put("/users/2", data={"name": "Updated Name", "job": "Lead QA"})
        BaseApiClient.assert_status(response, 200)
        assert response.json()["name"] == "Updated Name"

    def test_delete_user_returns_204(self, api_context, config):
        client = BaseApiClient(api_context, config.api_base_url)
        response = client.delete("/users/2")
        BaseApiClient.assert_status(response, 204)
