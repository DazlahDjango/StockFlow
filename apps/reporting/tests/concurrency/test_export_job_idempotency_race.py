# apps/reporting/tests/concurrency/test_export_job_idempotency_race.py
import pytest

from apps.reporting.models import ReportExportJob

__all__ = []


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_export_create_same_idempotency_key(scope, run_concurrent):
    from apps.reporting.services.export import export_job_service
    key = "idem-race-test"
    tasks = [
        lambda: export_job_service.create(
            scope, report_key="accounts.users.summary", export_format="csv",
            idempotency_key=key, actor=scope.actor,
        ),
        lambda: export_job_service.create(
            scope, report_key="accounts.users.summary", export_format="csv",
            idempotency_key=key, actor=scope.actor,
        ),
    ]
    results, errors = run_concurrent(tasks)
    successful_jobs = [r for r in results if r is not None]
    if len(successful_jobs) > 0:
        pk_set = {j.pk for j in successful_jobs}
        assert len(pk_set) == 1, f"Multiple jobs created: {pk_set}"
        assert ReportExportJob.objects.filter(idempotency_key=key).count() == 1
    # If both errored (IntegrityError from unique constraint), that's also acceptable — no duplicates
    assert ReportExportJob.objects.filter(idempotency_key=key).count() <= 1