# apps/reporting/tests/integration/test_executor_end_to_end.py
from apps.reporting.services.execution import report_executor

__all__ = []


def test_run_report_end_to_end_with_real_provider(e2e_scope, e2e_product):
    result = report_executor.run_report(e2e_scope, "catalog.products.summary", actor=e2e_scope.actor)
    assert result["total"] >= 1
    assert result["stock_tracked"] >= 1


def test_run_report_unknown_key_raises_end_to_end(e2e_scope):
    from apps.reporting.exceptions import ReportingReportNotFound
    import pytest
    with pytest.raises(ReportingReportNotFound):
        report_executor.run_report(e2e_scope, "does.not.exist", actor=e2e_scope.actor)


def test_saved_report_executes_through_executor(e2e_scope, e2e_owner, e2e_product):
    from apps.reporting.services.saved_report import saved_report_service
    saved = saved_report_service.create(
        e2e_scope,
        report_key="catalog.products.summary",
        name="E2E saved",
        parameters={},
        actor=e2e_scope.actor,
    )
    result = saved_report_service.run(e2e_scope, saved.pk, actor=e2e_scope.actor)
    assert result["total"] >= 1
    saved.refresh_from_db()
    assert saved.run_count == 1


def test_export_job_end_to_end_success(e2e_scope, e2e_tenant, e2e_owner, e2e_product):
    """Create export → task runs → job completes → download returns file bytes."""
    from apps.reporting.models import ReportExportJob
    from apps.reporting.services.export import export_job_service, export_dispatch
    from apps.reporting.tasks.exports.generate_report_export import generate_report_export
    job = export_job_service.create(
        e2e_scope, report_key="catalog.products.summary",
        export_format="csv", params={}, actor=e2e_scope.actor,
    )
    result = generate_report_export.apply(args=(job.pk, str(e2e_tenant.pk)))
    assert result.result["status"] == "completed"
    job.refresh_from_db()
    assert job.status == "completed"
    payload = export_job_service.download_payload(e2e_scope, job.pk, actor=e2e_scope.actor)
    assert payload["content_type"].startswith("text/csv")
    assert payload["file_size"] > 0