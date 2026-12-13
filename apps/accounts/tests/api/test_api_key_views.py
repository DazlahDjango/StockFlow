import pytest

pytestmark = pytest.mark.django_db


class TestAPIKeyViewSet:
    def test_create_key_returns_raw_key(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/api-keys/",
            {"name": "Test", "scopes": ["read"]},
            content_type="application/json",
        )
        assert res.status_code == 201
        body = res.json()["data"]
        assert body["api_key"]
        assert body["prefix"]

    def test_list_keys_never_returns_raw(self, authenticated_tenant_client, tenant):
        authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/api-keys/",
            {"name": "Test"},
            content_type="application/json",
        )
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/api-keys/",
        )
        assert res.status_code == 200
        for key in res.json()["data"]:
            assert "api_key" not in key
            assert "key_hash" not in key

    def test_revoke_key(self, authenticated_tenant_client, tenant):
        create = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/api-keys/",
            {"name": "Test"},
            content_type="application/json",
        ).json()["data"]
        res = authenticated_tenant_client.delete(
            f"/api/t/{tenant.slug}/accounts/api-keys/{create['key_id']}/",
        )
        assert res.status_code == 200