# apps/reporting/tests/api/test_execution_views.py
import pytest

__all__ = []


def test_run_report_ok(tenant_client, tenant_base_url, override_provider, response_data):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 5, "active": 3})
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary", "params": {"days": 30}},
        format="json",
    )
    assert response.status_code == 200, response.json()
    data = response_data(response)
    assert data["report_key"] == "accounts.users.summary"
    assert data["result"] == {"total": 5, "active": 3}


def test_run_report_unknown_key_404(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "does.not.exist"},
        format="json",
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] in ("reporting_report_not_found", "reporting_report_key_denied")


def test_run_report_missing_report_key_400(tenant_client, tenant_base_url):
    response = tenant_client.post(f"{tenant_base_url}/run/", data={}, format="json")
    assert response.status_code == 400


def test_run_report_with_meta(tenant_client, tenant_base_url, override_provider, response_data):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 1})
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary", "include_meta": True},
        format="json",
    )
    assert response.status_code == 200, response.json()
    data = response_data(response)
    assert "meta" in data
    assert data["meta"]["label"]
    assert data["meta"]["category"] == "accounts"


def test_run_report_invalid_params_400(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary", "params": "not-an-object"},
        format="json",
    )
    assert response.status_code == 400