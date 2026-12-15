# apps/reporting/tests/data/test_accounts_provider.py
import pytest

from apps.reporting.services.data import accounts

__all__ = []


def test_get_users_summary_returns_tenant_data(data_scope, data_user):
    result = accounts.get_users_summary(data_scope)
    assert result["total"] >= 1
    assert result["active"] >= 1


def test_get_users_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = accounts.get_users_summary(empty_scope)
    assert result["total"] == 0


def test_get_users_returns_only_own_tenant(data_scope, data_user, data_other_user):
    result = list(accounts.get_users(data_scope))
    user_ids = {u.pk for u in result}
    assert data_user.pk in user_ids
    assert data_other_user.pk not in user_ids


def test_get_mfa_summary_returns_tenant_data(data_scope, data_mfa_device):
    result = accounts.get_mfa_summary(data_scope)
    assert result["total_users"] >= 1
    assert result["mfa_enabled_users"] >= 1
    assert result["active_devices"] >= 1
    assert isinstance(result["by_type"], list)


def test_get_mfa_adoption_rate(data_scope, data_user, data_mfa_device):
    result = accounts.get_mfa_adoption_rate(data_scope)
    assert "total_users" in result
    assert "mfa_enabled_users" in result
    assert "adoption_rate_pct" in result


def test_get_mfa_summary_fails_closed_without_tenant():
    from types import SimpleNamespace
    empty_scope = SimpleNamespace(tenant=None)
    result = accounts.get_mfa_summary(empty_scope)
    assert result["total_users"] == 0


def test_get_audit_events_returns_only_own_tenant(data_scope, data_tenant, data_user):
    from apps.common.models import AuditEvent
    from apps.common.constants import AuditAction
    AuditEvent.objects.create(
        tenant=data_tenant, actor=data_user, action=AuditAction.CREATE,
        target_type="accounts.user", target_id=str(data_user.pk),
    )
    events = list(accounts.get_audit_events(data_scope))
    assert len(events) >= 1
    assert all(e.tenant_id == data_tenant.pk for e in events)


def test_get_users_by_status_shape(data_scope, data_user):
    result = accounts.get_users_by_status(data_scope)
    assert isinstance(result, list)
    if result:
        assert "status" in result[0]
        assert "count" in result[0]