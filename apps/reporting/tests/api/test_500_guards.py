# apps/reporting/tests/api/test_500_guards.py
import pytest

__all__ = []


@pytest.mark.parametrize("bad_days", ["-1", "0", "abc", "", "999999999999"])
def test_dashboard_malformed_days_does_not_500(tenant_client, tenant_base_url, bad_days):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/?days={bad_days}")
    assert response.status_code in (200, 400), response.data


def test_movement_history_with_bad_product_id_no_500(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/detail/movements/?product_id=abc")
    assert response.status_code in (200, 400)


def test_export_detail_bad_id_no_500(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/exports/not-an-int/")
    assert response.status_code == 404


def test_saved_report_detail_bad_id_no_500(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/not-an-int/")
    assert response.status_code == 404


def test_run_report_with_huge_params_no_500(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "accounts.users.summary", "params": {"days": 99999999}},
        format="json",
    )
    assert response.status_code in (200, 400, 422), response.json()


def test_low_stock_negative_threshold_no_500(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/low-stock/?threshold=-5")
    assert response.status_code in (200, 400)