# apps/reporting/tests/isolation/test_ignored_tenant_headers.py
import pytest

from apps.reporting.models import ReportExportJob
from apps.reporting.tests.factories import ReportExportJobFactory

__all__ = []


def test_x_tenant_id_header_is_ignored(
    tenant_client, tenant_base_url, tenant, other_tenant, owner_user, other_user,
):
    """A header claiming a different tenant should not change which tenant the request runs under."""
    other_job = ReportExportJobFactory(tenant=other_tenant, requested_by=other_user)
    response = tenant_client.get(
        f"{tenant_base_url}/exports/{other_job.pk}/",
        HTTP_X_TENANT_ID=str(other_tenant.pk),
        HTTP_X_TENANT_SLUG=other_tenant.slug,
    )
    assert response.status_code in (403, 404)


def test_tenant_field_in_body_is_ignored_on_export_create(
    tenant_client, tenant_base_url, tenant, other_tenant,
):
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={
            "report_key": "accounts.users.summary",
            "format": "csv",
            "tenant": str(other_tenant.pk),
            "tenant_id": str(other_tenant.pk),
        },
        format="json",
    )
    assert response.status_code in (202, 400, 403)
    if response.status_code == 202:
        job = ReportExportJob.objects.filter(report_key="accounts.users.summary").order_by("-created_at").first()
        assert job is not None
        assert job.tenant_id == tenant.pk
        assert job.tenant_id != other_tenant.pk


def test_warehouse_header_cannot_escape_tenant_warehouses(
    tenant_client, tenant_base_url, tenant, other_reporting_warehouse, override_provider=None,
):
    """X-Warehouse-Ids with another tenant's warehouse id should not leak that warehouse's data."""
    response = tenant_client.get(
        f"{tenant_base_url}/dashboard/stock-by-location/",
        HTTP_X_WAREHOUSE_IDS=str(other_reporting_warehouse.pk),
    )
    assert response.status_code == 200
    data = response.json().get("data", response.json())
    for row in data.get("rows", []):
        assert row.get("warehouse_id") != str(other_reporting_warehouse.pk)