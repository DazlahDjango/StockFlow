# apps/reporting/tests/services/export/test_export_dispatch.py
import pytest

from apps.reporting.exceptions import ReportingExportJobNotFound
from apps.reporting.services.export import export_dispatch
from apps.reporting.tests.factories import ReportExportJobFactory

__all__ = []


def test_enqueue_export_unknown_job_raises(db):
    with pytest.raises(ReportingExportJobNotFound):
        export_dispatch.enqueue_export(999999)


def test_enqueue_export_calls_task_delay(scope, tenant, owner_user, monkeypatch):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    captured = {}

    class FakeAsync:
        id = "task-abc-123"

    def fake_delay(job_id, tenant_id):
        captured["job_id"] = job_id
        captured["tenant_id"] = tenant_id
        return FakeAsync()

    from apps.reporting.tasks.exports import generate_report_export as gen_module
    monkeypatch.setattr(gen_module.generate_report_export, "delay", fake_delay, raising=False)
    result = export_dispatch.enqueue_export(job.pk)
    assert result["job_id"] == str(job.pk)
    assert result["task_id"] == "task-abc-123"
    assert captured["job_id"] == job.pk
    assert captured["tenant_id"] == str(tenant.pk)


def test_cancel_export_task_no_task_id(db, tenant, owner_user):
    job = ReportExportJobFactory(
        tenant=tenant, requested_by=owner_user, status="pending", task_id=""
    )
    result = export_dispatch.cancel_export_task(job.pk, task_id="")
    assert result is False