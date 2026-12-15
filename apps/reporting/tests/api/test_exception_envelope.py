# apps/reporting/tests/api/test_exception_envelope.py
import pytest

__all__ = []


def test_domain_error_envelope_shape(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/exports/999999/")
    assert response.status_code == 404
    data = response.json()
    assert "error" in data
    assert set(data["error"].keys()) >= {"code", "message", "status"}
    assert data["error"]["status"] == 404
    assert data["error"]["code"] == "reporting_export_job_not_found"


def test_saved_report_not_found_envelope(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/saved-reports/999999/")
    assert response.status_code == 404
    data = response.json()
    assert data["error"]["code"] == "reporting_saved_report_not_found"


def test_validation_error_envelope(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={"report_key": "accounts.users.summary", "format": "invalid"},
        format="json",
    )
    assert response.status_code == 400
    data = response.json()
    assert data["error"]["code"] == "validation_error"


def test_permission_error_envelope(tenant, tenant_base_url):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(f"{tenant_base_url}/dashboard/")
    assert response.status_code in (401, 403)
    data = response.json()
    assert "error" in data


def test_export_state_transition_error_envelope(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    response = tenant_client.post(f"{tenant_base_url}/exports/{job.pk}/cancel/")
    assert response.status_code == 409
    data = response.json()
    assert data["error"]["code"] == "reporting_export_state_transition_invalid"