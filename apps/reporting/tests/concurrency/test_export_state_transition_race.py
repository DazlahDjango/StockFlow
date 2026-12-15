# apps/reporting/tests/concurrency/test_export_state_transition_race.py
import pytest

from apps.reporting.models import ReportExportJob
from apps.reporting.tests.factories import ReportExportJobFactory

__all__ = []


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_mark_running_only_one_succeeds(scope, tenant, owner_user, run_concurrent):
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="pending")
    from apps.reporting.services.export import export_job_service
    tasks = [
        lambda: export_job_service.mark_running(job.pk),
        lambda: export_job_service.mark_running(job.pk),
    ]
    results, errors = run_concurrent(tasks)
    successes = [r for r in results if r is not None]
    failures = [e for e in errors if e is not None]
    assert len(successes) == 1, f"Expected exactly one success, got {len(successes)}"
    assert len(failures) == 1, f"Expected exactly one failure, got {len(failures)}"


@pytest.mark.concurrency
@pytest.mark.django_db(transaction=True)
def test_concurrent_complete_and_cancel_one_wins(scope, tenant, owner_user, run_concurrent):
    from apps.reporting.services.export import export_job_service
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user, status="running")
    tasks = [
        lambda: export_job_service.mark_completed(
            job.pk, content=b"data", file_name="f.csv", content_type="text/csv", row_count=1,
        ),
        lambda: export_job_service.cancel(scope, job.pk, actor=scope.actor),
    ]
    results, errors = run_concurrent(tasks)
    successes = [r for r in results if r is not None]
    assert len(successes) == 1
    job.refresh_from_db()
    assert job.status in ("completed", "cancelled")