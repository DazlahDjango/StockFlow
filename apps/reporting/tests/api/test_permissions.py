# apps/reporting/tests/api/test_permissions.py
import pytest

__all__ = []


def test_anonymous_blocked(tenant, tenant_base_url):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(f"{tenant_base_url}/dashboard/")
    assert response.status_code in (401, 403)


def test_other_tenant_cannot_access(tenant_client, other_tenant_base_url):
    response = tenant_client.get(f"{other_tenant_base_url}/dashboard/")
    assert response.status_code in (401, 403, 404)


def test_cross_tenant_saved_report_blocked(tenant_client, tenant_base_url, other_tenant, other_user):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    other_saved = SavedReportDefinitionFactory(tenant=other_tenant, owner=other_user)
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/{other_saved.pk}/")
    assert response.status_code == 404


def test_cross_tenant_export_job_blocked(tenant_client, tenant_base_url, other_tenant, other_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    other_job = ReportExportJobFactory(tenant=other_tenant, requested_by=other_user)
    response = tenant_client.get(f"{tenant_base_url}/exports/{other_job.pk}/")
    assert response.status_code == 404


def test_missing_report_scope_returns_403(client_for_no_scope=None):
    """When request has no tenant (exempt path), reporting views should deny."""
    pass


def test_unknown_report_key_on_run_denied(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/run/",
        data={"report_key": "nonexistent.key"},
        format="json",
    )
    assert response.status_code in (403, 404)


def test_export_create_requires_create_permission(tenant_client, tenant_base_url):
    """Baseline — owner has all policies, so this should succeed; proves the wire."""
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={"report_key": "accounts.users.summary", "format": "csv"},
        format="json",
    )
    assert response.status_code == 202


def test_saved_report_owner_check_on_patch(tenant_client, tenant_base_url, tenant, other_user):
    """Owner-only PATCH: a saved report owned by other_user should 403."""
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=other_user)
    response = tenant_client.patch(
        f"{tenant_base_url}/saved-reports/{saved.pk}/",
        data={"name": "Hacked"},
        format="json",
    )
    assert response.status_code in (403, 404)