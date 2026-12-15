# apps/reporting/tests/integration/test_accounts_mfa_to_reporting.py
from apps.reporting.services.execution import report_executor

__all__ = []


def test_mfa_summary_via_run_report_end_to_end(e2e_scope, e2e_tenant_with_mfa, e2e_mfa_device):
    result = report_executor.run_report(e2e_scope, "accounts.mfa.summary", params={"days": 180}, actor=e2e_scope.actor)
    assert result["total_users"] >= 1
    assert result["mfa_enabled_users"] >= 1
    assert result["active_devices"] >= 1
    assert isinstance(result["by_type"], list)
    assert any(t["mfa_type"] == "totp" for t in result["by_type"])


def test_users_summary_via_run_report_end_to_end(e2e_scope, e2e_tenant_with_mfa):
    result = report_executor.run_report(e2e_scope, "accounts.users.summary", actor=e2e_scope.actor)
    assert result["total"] >= 1
    assert result["active"] >= 1


def test_report_run_recorded_for_end_to_end_call(e2e_scope, e2e_tenant_with_mfa, e2e_mfa_device):
    from apps.reporting.models import ReportRun
    report_executor.run_report(e2e_scope, "accounts.mfa.summary", actor=e2e_scope.actor)
    assert ReportRun.objects.filter(tenant=e2e_scope.tenant, report_key="accounts.mfa.summary").count() == 1