# apps/reporting/tests/isolation/test_url_manipulation.py
import pytest

from apps.reporting.models import DailyStockSnapshot
from apps.reporting.tests.factories import DailyStockSnapshotFactory

__all__ = []


def test_tenant_a_user_cannot_access_tenant_b_reporting_url(
    tenant_client, other_tenant, other_tenant_base_url, tenant,
):
    """A valid token for tenant A against tenant B's URL is rejected."""
    DailyStockSnapshotFactory(tenant=other_tenant)
    response = tenant_client.get(f"{other_tenant_base_url}/dashboard/")
    assert response.status_code in (401, 403, 404)


def test_tenant_a_user_cannot_access_tenant_b_saved_report(
    tenant_client, tenant_base_url, other_tenant, other_user,
):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    other_saved = SavedReportDefinitionFactory(tenant=other_tenant, owner=other_user)
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/{other_saved.pk}/")
    assert response.status_code in (403, 404)


def test_tenant_a_user_cannot_download_tenant_b_export(
    tenant_client, tenant_base_url, other_tenant, other_user,
):
    from apps.reporting.services.export import export_job_service
    from apps.reporting.tests.factories import ReportExportJobFactory
    other_job = ReportExportJobFactory(tenant=other_tenant, requested_by=other_user, status="running")
    export_job_service.mark_completed(
        other_job.pk, content=b"secret", file_name="secret.csv",
        content_type="text/csv", row_count=1,
    )
    response = tenant_client.get(f"{tenant_base_url}/exports/{other_job.pk}/download/")
    assert response.status_code in (403, 404)


def test_cross_tenant_id_in_body_is_ignored_on_create(
    tenant_client, tenant_base_url, tenant, other_tenant,
):
    """If a client sends a tenant_id in the body, the server should use the URL tenant, not the body."""
    response = tenant_client.post(
        f"{tenant_base_url}/saved-reports/",
        data={
            "report_key": "accounts.users.summary",
            "name": "Body Tenant Test",
            "tenant_id": str(other_tenant.pk),
        },
        format="json",
    )
    if response.status_code == 201:
        from apps.reporting.models import SavedReportDefinition
        created = SavedReportDefinition.objects.filter(name="Body Tenant Test").first()
        assert created is not None
        assert created.tenant_id == tenant.pk
        assert created.tenant_id != other_tenant.pk


def test_malformed_tenant_slug_returns_error(db):
    """An invalid tenant slug in the URL is rejected by TenantContextMiddleware."""
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get("/api/t/nonexistent-tenant-slug/reporting/dashboard/")
    assert response.status_code in (401, 403, 404)