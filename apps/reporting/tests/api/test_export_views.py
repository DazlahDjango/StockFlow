# apps/reporting/tests/api/test_export_views.py
import pytest

from apps.reporting.models import ReportExportJob

__all__ = []


def test_export_create_ok(tenant_client, tenant_base_url, owner_user, response_data):
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={"report_key": "accounts.users.summary", "format": "csv", "params": {"days": 30}},
        format="json",
    )
    assert response.status_code == 202
    data = response_data(response)
    assert data["report_key"] == "accounts.users.summary"
    assert data["format"] == "csv"
    assert data["status"] == "pending"
    assert ReportExportJob.objects.filter(report_key="accounts.users.summary").exists()


def test_export_create_unknown_format_400(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={"report_key": "accounts.users.summary", "format": "docx"},
        format="json",
    )
    assert response.status_code == 400


def test_export_create_unknown_key_400(tenant_client, tenant_base_url):
    response = tenant_client.post(
        f"{tenant_base_url}/exports/create/",
        data={"report_key": "does.not.exist", "format": "csv"},
        format="json",
    )
    assert response.status_code == 400


def test_export_list_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import ReportExportJobFactory
    ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    response = tenant_client.get(f"{tenant_base_url}/exports/")
    assert response.status_code == 200
    data = response_data(response)
    assert isinstance(data, list)
    assert len(data) == 2


def test_export_list_filter_by_status(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import ReportExportJobFactory
    ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    response = tenant_client.get(f"{tenant_base_url}/exports/?status=pending")
    assert response.status_code == 200
    data = response_data(response)
    assert len(data) == 1
    assert data[0]["status"] == "pending"


def test_export_detail_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    response = tenant_client.get(f"{tenant_base_url}/exports/{job.pk}/")
    assert response.status_code == 200
    assert response_data(response)["id"] == job.pk


def test_export_detail_404_unknown(tenant_client, tenant_base_url):
    response = tenant_client.get(f"{tenant_base_url}/exports/999999/")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "reporting_export_job_not_found"


def test_export_status_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending", task_id="abc")
    response = tenant_client.get(f"{tenant_base_url}/exports/{job.pk}/status/")
    assert response.status_code == 200
    data = response_data(response)
    assert data["status"] == "pending"
    assert data["task_id"] == "abc"


def test_export_download_not_ready_409(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    response = tenant_client.get(f"{tenant_base_url}/exports/{job.pk}/download/")
    assert response.status_code == 409


def test_export_download_completed_returns_file(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.services.export import export_job_service
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    export_job_service.mark_completed(
        job.pk, content=b"a,b\n1,2\n", file_name="report.csv",
        content_type="text/csv", row_count=1,
    )
    response = tenant_client.get(f"{tenant_base_url}/exports/{job.pk}/download/")
    assert response.status_code == 200
    assert response["Content-Type"] == "text/csv"
    assert "attachment" in response["Content-Disposition"]
    assert b"a,b" in response.content


def test_export_cancel_ok(tenant_client, tenant_base_url, tenant, owner_user, response_data):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    response = tenant_client.post(f"{tenant_base_url}/exports/{job.pk}/cancel/")
    assert response.status_code == 200
    assert response_data(response)["status"] == "cancelled"


def test_export_cancel_terminal_409(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    response = tenant_client.post(f"{tenant_base_url}/exports/{job.pk}/cancel/")
    assert response.status_code == 409


def test_export_delete_ok(tenant_client, tenant_base_url, tenant, owner_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    response = tenant_client.delete(f"{tenant_base_url}/exports/{job.pk}/delete/")
    assert response.status_code == 204
    job.refresh_from_db()
    assert job.is_deleted is True