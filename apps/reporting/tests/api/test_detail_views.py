# apps/reporting/tests/api/test_detail_views.py
__all__ = []


def test_movement_history_list_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/movements/")
    assert response.status_code == 200
    assert isinstance(response_data(response), list)


def test_movement_history_summary_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/movements/summary/")
    assert response.status_code == 200
    data = response_data(response)
    assert "movements" in data
    assert "by_type" in data


def test_sales_summary_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/sales/summary/")
    assert response.status_code == 200
    data = response_data(response)
    assert "orders" in data
    assert "approvals" in data


def test_sales_pipeline_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/sales/pipeline/")
    assert response.status_code == 200
    data = response_data(response)
    assert "orders_by_status" in data
    assert "fulfilments_by_status" in data


def test_supplier_summary_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/suppliers/summary/")
    assert response.status_code == 200
    data = response_data(response)
    assert "suppliers" in data
    assert "documents" in data


def test_supplier_performance_ok(tenant_client, tenant_base_url, response_data):
    response = tenant_client.get(f"{tenant_base_url}/detail/suppliers/performance/")
    assert response.status_code == 200
    data = response_data(response)
    assert "lead_time" in data
    assert "fulfillment_rate" in data