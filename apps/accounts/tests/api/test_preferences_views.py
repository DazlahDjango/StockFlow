import pytest

pytestmark = pytest.mark.django_db


class TestPreferencesView:
    def test_get_preferences(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/me/preferences/",
        )
        assert res.status_code == 200
        assert "enabled_channels" in res.json()["data"]

    def test_patch_preferences(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.patch(
            f"/api/t/{tenant.slug}/accounts/me/preferences/",
            {"theme": "dark", "marketing_opt_in": True},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["data"]["theme"] == "dark"


class TestResetPreferences:
    def test_reset_restores_defaults(self, authenticated_tenant_client, tenant):
        authenticated_tenant_client.patch(
            f"/api/t/{tenant.slug}/accounts/me/preferences/",
            {"marketing_opt_in": True},
            content_type="application/json",
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/me/preferences/reset/",
            content_type="application/json",
        )
        assert res.status_code == 200
        assert res.json()["data"]["marketing_opt_in"] is False