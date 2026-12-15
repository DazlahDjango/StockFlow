# apps/reporting/tests/services/export/test_export_job_service.py
import pytest
from django.core.files.base import ContentFile

from apps.reporting.exceptions import (
    ReportingExportEmpty,
    ReportingExportExpired,
    ReportingExportFormatInvalid,
    ReportingExportJobNotFound,
    ReportingExportNotReady,
    ReportingExportStateTransitionError,
    ReportingExportTooLarge,
)
from apps.reporting.models import ReportExportJob
from apps.reporting.services.export import export_job_service
from apps.reporting.tests.factories import ReportExportJobFactory

__all__ = []


def test_create_creates_pending_job(scope, owner_user):
    job = export_job_service.create(
        scope, report_key="accounts.users.summary", export_format="csv", params={"days": 30},
        actor=scope.actor,
    )
    assert job.pk is not None
    assert job.status == "pending"
    assert job.format == "csv"
    assert job.report_key == "accounts.users.summary"
    assert job.tenant_id == scope.tenant_id
    assert job.requested_by_id == owner_user.pk


def test_create_rejects_unknown_format(scope):
    with pytest.raises(ReportingExportFormatInvalid):
        export_job_service.create(scope, report_key="accounts.users.summary", export_format="docx", actor=scope.actor)


def test_create_is_idempotent_on_same_inputs(scope):
    job_1 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", params={"days": 30}, actor=scope.actor)
    job_2 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", params={"days": 30}, actor=scope.actor)
    assert job_1.pk == job_2.pk


def test_create_with_explicit_idempotency_key(scope):
    job_1 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", idempotency_key="abc123", actor=scope.actor)
    job_2 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", idempotency_key="abc123", actor=scope.actor)
    assert job_1.pk == job_2.pk


def test_create_different_params_creates_new_job(scope):
    job_1 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", params={"days": 30}, actor=scope.actor)
    job_2 = export_job_service.create(scope, report_key="accounts.users.summary", export_format="csv", params={"days": 90}, actor=scope.actor)
    assert job_1.pk != job_2.pk


def test_get_unknown_job_raises(scope):
    with pytest.raises(ReportingExportJobNotFound):
        export_job_service.get(scope, 999999)


def test_get_returns_job(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    fetched = export_job_service.get(scope, job.pk)
    assert fetched.pk == job.pk


def test_list_jobs_filters_by_status(scope, tenant):
    ReportExportJobFactory(tenant=tenant, status="pending")
    ReportExportJobFactory(tenant=tenant, status="completed")
    pending = list(export_job_service.list_jobs(scope, status="pending"))
    assert len(pending) == 1
    assert pending[0].status == "pending"


def test_mark_running_transitions_status(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    updated = export_job_service.mark_running(job.pk)
    assert updated.status == "running"
    assert updated.started_at is not None


def test_mark_running_from_wrong_state_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    with pytest.raises(ReportingExportStateTransitionError):
        export_job_service.mark_running(job.pk)


def test_mark_completed_transitions_and_sets_file(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    updated = export_job_service.mark_completed(
        job.pk,
        content=b"a,b\n1,2\n",
        file_name="report.csv",
        content_type="text/csv",
        row_count=1,
    )
    assert updated.status == "completed"
    assert updated.file_name == "report.csv"
    assert updated.row_count == 1
    assert updated.completed_at is not None
    assert updated.expires_at is not None


def test_mark_completed_empty_rows_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    with pytest.raises(ReportingExportEmpty):
        export_job_service.mark_completed(
            job.pk, content=b"", file_name="report.csv", content_type="text/csv", row_count=0,
        )


def test_mark_completed_too_large_raises(scope, tenant, owner_user, override_provider):
    from apps.reporting.constants import EXPORT_JOB_MAX_ROWS
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    with pytest.raises(ReportingExportTooLarge):
        export_job_service.mark_completed(
            job.pk, content=b"data", file_name="report.csv",
            content_type="text/csv", row_count=EXPORT_JOB_MAX_ROWS + 1,
        )


def test_mark_completed_from_wrong_state_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    with pytest.raises(ReportingExportStateTransitionError):
        export_job_service.mark_completed(
            job.pk, content=b"data", file_name="report.csv",
            content_type="text/csv", row_count=1,
        )


def test_mark_failed_transitions_status(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    updated = export_job_service.mark_failed(job.pk, error_message="provider blew up")
    assert updated.status == "failed"
    assert "provider blew up" in updated.error_message


def test_mark_failed_from_completed_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    with pytest.raises(ReportingExportStateTransitionError):
        export_job_service.mark_failed(job.pk, error_message="late failure")


def test_cancel_pending_job(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    cancelled = export_job_service.cancel(scope, job.pk, actor=scope.actor)
    assert cancelled.status == "cancelled"


def test_cancel_terminal_job_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="completed")
    with pytest.raises(ReportingExportStateTransitionError):
        export_job_service.cancel(scope, job.pk, actor=scope.actor)


def test_cancel_non_owner_raises(scope, tenant, other_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=other_user, status="pending")
    with pytest.raises(Exception):
        export_job_service.cancel(scope, job.pk, actor=scope.actor)


def test_delete_soft_deletes_job(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    result = export_job_service.delete(scope, job.pk, actor=scope.actor)
    assert result is True
    job.refresh_from_db()
    assert job.is_deleted is True


def test_download_payload_not_ready_raises(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    with pytest.raises(ReportingExportNotReady):
        export_job_service.download_payload(scope, job.pk, actor=scope.actor)


def test_download_payload_completed_returns_payload(scope, tenant, owner_user):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    export_job_service.mark_completed(
        job.pk, content=b"a,b\n1,2\n", file_name="report.csv",
        content_type="text/csv", row_count=1,
    )
    payload = export_job_service.download_payload(scope, job.pk, actor=scope.actor)
    assert payload["content_type"] == "text/csv"
    assert payload["file_name"] == "report.csv"
    assert payload["file_size"] > 0


def test_download_payload_expired_raises(scope, tenant, owner_user):
    from django.utils import timezone
    from datetime import timedelta
    job = ReportExportJobFactory(
        tenant=tenant, requested_by=owner_user, status="running",
    )
    export_job_service.mark_completed(
        job.pk, content=b"a,b\n1,2\n", file_name="report.csv",
        content_type="text/csv", row_count=1,
    )
    job.refresh_from_db()
    job.expires_at = timezone.now() - timedelta(days=1)
    job.save(update_fields=["expires_at"])
    with pytest.raises(ReportingExportExpired):
        export_job_service.download_payload(scope, job.pk, actor=scope.actor)


def test_prune_expired_soft_deletes_old_jobs(scope, tenant, owner_user):
    from django.utils import timezone
    from datetime import timedelta
    job = ReportExportJobFactory(
        tenant=tenant, requested_by=owner_user, status="completed",
        expires_at=timezone.now() - timedelta(days=10),
    )
    count = export_job_service.prune_expired()
    assert count >= 1
    job.refresh_from_db()
    assert job.is_deleted is True