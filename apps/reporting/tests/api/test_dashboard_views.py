# apps/reporting/tests/api/test_dashboard_views.py
import pytest

__all__ = []


def test_dashboard_composite_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/")
    assert response.status_code == 200
    data = response_data(response)
    assert set(data.keys()) == {
        "kpi", "inventory_overview", "stock_by_location", "stock_by_category",
        "low_stock", "top_moving", "purchase_order_summary", "stock_summary",
        "recent_activity", "warehouse_utilization",
    }


def test_dashboard_composite_custom_days(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/?days=7")
    assert response.status_code == 200
    assert response_data(response)["kpi"]["window_days"] == 7


def test_kpi_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/kpi/")
    assert response.status_code == 200
    data = response_data(response)
    assert "total_products" in data
    assert "total_stock_units" in data
    assert "window_days" in data


def test_inventory_overview_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/inventory-overview/")
    assert response.status_code == 200
    data = response_data(response)
    assert "source" in data
    assert "series" in data


def test_stock_by_location_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/stock-by-location/")
    assert response.status_code == 200
    assert "rows" in response_data(response)


def test_stock_by_category_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/stock-by-category/")
    assert response.status_code == 200
    data = response_data(response)
    assert "rows" in data
    assert "total" in data


def test_low_stock_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/low-stock/")
    assert response.status_code == 200
    data = response_data(response)
    assert "threshold" in data
    assert "rows" in data


def test_low_stock_custom_threshold(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/low-stock/?threshold=5&limit=20")
    assert response.status_code == 200
    assert response_data(response)["threshold"] == "5"


def test_top_moving_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/top-moving/")
    assert response.status_code == 200
    data = response_data(response)
    assert "days" in data
    assert "rows" in data


def test_purchase_order_summary_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/purchase-order-summary/")
    assert response.status_code == 200
    data = response_data(response)
    assert "total" in data
    assert "segments" in data


def test_stock_summary_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/stock-summary/")
    assert response.status_code == 200
    data = response_data(response)
    assert "stock_in" in data
    assert "stock_out" in data
    assert "net_change" in data


def test_recent_activity_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/recent-activity/")
    assert response.status_code == 200
    assert "rows" in response_data(response)


def test_warehouse_utilization_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/warehouse-utilization/")
    assert response.status_code == 200
    assert "rows" in response_data(response)


def test_dashboard_requires_auth(api_client_for, tenant, tenant_base_url):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(f"{tenant_base_url}/dashboard/")
    assert response.status_code in (401, 403)


def test_dashboard_malformed_days_uses_default(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/dashboard/?days=notanumber")
    assert response.status_code == 200
    assert response_data(response)["kpi"]["window_days"] == 30