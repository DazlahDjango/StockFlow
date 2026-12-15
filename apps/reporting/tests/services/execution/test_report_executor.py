# apps/reporting/tests/services/execution/test_report_executor.py
import pytest

from apps.reporting.exceptions import (
    ReportingPermissionDenied,
    ReportingProviderExecutionError,
    ReportingProviderInvalid,
    ReportingProviderNotFound,
    ReportingReportNotFound,
    ReportingScopeInvalid,
)
from apps.reporting.models import ReportRun
from apps.reporting.services.execution import report_executor

__all__ = []


def test_run_report_happy_path(scope, override_provider):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 5, "active": 3})
    result = report_executor.run_report(scope, "accounts.users.summary", params={"days": 30}, actor=scope.actor)
    assert result == {"total": 5, "active": 3}


def test_run_report_records_report_run(scope, override_provider):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 1})
    report_executor.run_report(scope, "accounts.users.summary", params={}, actor=scope.actor, record=True, audit=False)
    assert ReportRun.objects.for_scope(scope).filter(report_key="accounts.users.summary").count() == 1
    run = ReportRun.objects.for_scope(scope).get(report_key="accounts.users.summary")
    assert run.succeeded is True
    assert run.parameters == {}


def test_run_report_unknown_key_raises(scope):
    with pytest.raises(ReportingReportNotFound):
        report_executor.run_report(scope, "does.not.exist", actor=scope.actor)


def test_run_report_provider_error_wraps(scope, override_provider):
    def _boom(scope, **kw):
        raise RuntimeError("provider blew up")
    override_provider("accounts", "get_users_summary", _boom)
    with pytest.raises(ReportingProviderExecutionError):
        report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor)


def test_run_report_provider_error_records_failed_run(scope, override_provider):
    def _boom(scope, **kw):
        raise RuntimeError("provider blew up")
    override_provider("accounts", "get_users_summary", _boom)
    with pytest.raises(ReportingProviderExecutionError):
        report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor)
    run = ReportRun.objects.for_scope(scope).get(report_key="accounts.users.summary")
    assert run.succeeded is False
    assert "RuntimeError" in run.error_message


def test_run_report_domain_error_propagates(scope, override_provider):
    from apps.reporting.exceptions import ReportingDomainError

    def _boom(scope, **kw):
        raise ReportingDomainError("some domain problem")

    override_provider("accounts", "get_users_summary", _boom)
    with pytest.raises(ReportingDomainError):
        report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor)


def test_run_report_records_row_count_for_dict(scope, override_provider):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"rows": [1, 2, 3, 4]})
    report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor, audit=False)
    run = ReportRun.objects.for_scope(scope).get(report_key="accounts.users.summary")
    assert run.row_count == 4


def test_run_report_records_row_count_for_list(scope, override_provider):
    override_provider("accounts", "get_users_summary", lambda scope, **kw: [1, 2, 3])
    report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor, audit=False)
    run = ReportRun.objects.for_scope(scope).get(report_key="accounts.users.summary")
    assert run.row_count == 3


def test_run_report_missing_actor_raises(scope, override_provider):
    from apps.common.services.context import request_context

    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 0})
    with request_context(actor=None, tenant=scope.tenant):
        with pytest.raises(ReportingPermissionDenied):
            report_executor.run_report(scope, "accounts.users.summary", actor=None)


def test_system_report_skips_actor_auth_but_requires_scope(scope, override_provider):
    from apps.common.services.context import request_context

    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 0})
    with request_context(actor=None, tenant=scope.tenant):
        result = report_executor.run_report(
            scope,
            "accounts.users.summary",
            actor=None,
            record=False,
            audit=False,
            system=True,
        )
        assert result == {"total": 0}
        with pytest.raises(ReportingScopeInvalid):
            report_executor.run_report(
                None,
                "accounts.users.summary",
                actor=None,
                record=False,
                audit=False,
                system=True,
            )


def test_run_report_audits_when_requested(scope, override_provider):
    from apps.common.models import AuditEvent
    override_provider("accounts", "get_users_summary", lambda scope, **kw: {"total": 0})
    report_executor.run_report(scope, "accounts.users.summary", actor=scope.actor, record=False, audit=True)
    events = AuditEvent.objects.filter(tenant=scope.tenant, target_type="reporting.report")
    assert events.filter(target_id="accounts.users.summary").exists()