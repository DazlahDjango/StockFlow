# apps/reporting/tests/services/report_run/test_report_run_service.py
from datetime import timedelta

from django.utils import timezone

from apps.reporting.models import ReportRun
from apps.reporting.services.report_run import report_run_service
from apps.reporting.tests.factories import ReportRunFactory

__all__ = []


def test_record_success(scope, owner_user):
    run = report_run_service.record_success(
        scope, report_key="accounts.users.summary", duration_ms=42,
        row_count=10, parameters={"days": 30}, actor=scope.actor,
    )
    assert run.pk is not None
    assert run.succeeded is True
    assert run.duration_ms == 42
    assert run.row_count == 10
    assert run.report_key == "accounts.users.summary"


def test_record_failure(scope, owner_user):
    run = report_run_service.record_failure(
        scope, report_key="accounts.users.summary", duration_ms=100,
        error_message="provider blew up", actor=scope.actor,
    )
    assert run.succeeded is False
    assert "provider blew up" in run.error_message


def test_list_runs_returns_own_tenant(scope, tenant, other_tenant, override_provider):
    own = ReportRunFactory(tenant=tenant)
    other = ReportRunFactory(tenant=other_tenant)
    override_provider(
        "reporting", "get_report_runs",
        lambda scope, **kw: ReportRun.objects.for_scope(scope),
    )
    runs = list(report_run_service.list_runs(scope))
    ids = {r.pk for r in runs}
    assert own.pk in ids
    assert other.pk not in ids


def test_list_runs_filter_by_report_key(scope, tenant, override_provider):
    ReportRunFactory(tenant=tenant, report_key="accounts.users.summary")
    ReportRunFactory(tenant=tenant, report_key="accounts.mfa.summary")
    override_provider(
        "reporting", "get_report_runs",
        lambda scope, report_key=None, **kw: ReportRun.objects.for_scope(scope).filter(
            **({"report_key": report_key} if report_key else {})
        ),
    )
    runs = list(report_run_service.list_runs(scope, report_key="accounts.mfa.summary"))
    assert len(runs) == 1
    assert runs[0].report_key == "accounts.mfa.summary"


def test_get_run(scope, tenant):
    run = ReportRunFactory(tenant=tenant)
    fetched = report_run_service.get_run(scope, run.pk)
    assert fetched.pk == run.pk


def test_get_run_unknown_returns_none(scope):
    assert report_run_service.get_run(scope, 999999) is None


def test_prune_removes_old_runs(scope, tenant):
    cutoff = timezone.now() - timedelta(days=30)
    old_run = ReportRunFactory(
        tenant=tenant,
    )
    ReportRun.objects.filter(pk=old_run.pk).update(created_at=cutoff - timedelta(days=370))
    count = report_run_service.prune(scope, before=cutoff, actor=scope.actor)
    assert count >= 1
    assert not ReportRun.objects.for_scope(scope).filter(pk=old_run.pk).exists()


def test_run_timer_context_manager():
    with report_run_service.run_timer() as state:
        assert "started_at" in state
        assert "duration_ms" in state
    assert state["duration_ms"] >= 0