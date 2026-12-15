# apps/reporting/tests/services/activity/test_activity_ingest.py
from apps.reporting.models import ActivityFeedEntry
from apps.reporting.services.activity import activity_ingest

__all__ = []


def _audit_event(event_id, action="create", target_type="accounts.user", target_id="1", metadata=None):
    from types import SimpleNamespace
    from django.utils import timezone
    return SimpleNamespace(
        id=event_id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        actor=None,
        created_at=timezone.now(),
        metadata=metadata or {},
    )


def test_ingest_from_accounts_creates_entries(scope, override_provider):
    events = [_audit_event(1), _audit_event(2)]
    override_provider("accounts", "get_audit_events", lambda scope, **kw: events)
    result = activity_ingest.ingest_from_accounts(scope, actor=scope.actor)
    assert result["created"] == 2
    assert result["updated"] == 0
    assert ActivityFeedEntry.objects.for_scope(scope).filter(source="accounts").count() == 2


def test_ingest_from_accounts_is_idempotent(scope, override_provider):
    events = [_audit_event(1)]
    override_provider("accounts", "get_audit_events", lambda scope, **kw: events)
    activity_ingest.ingest_from_accounts(scope, actor=scope.actor)
    result = activity_ingest.ingest_from_accounts(scope, actor=scope.actor)
    assert result["updated"] == 1
    assert result["created"] == 0
    assert ActivityFeedEntry.objects.for_scope(scope).filter(source="accounts").count() == 1


def test_ingest_from_accounts_empty(scope, override_provider):
    override_provider("accounts", "get_audit_events", lambda scope, **kw: [])
    result = activity_ingest.ingest_from_accounts(scope, actor=scope.actor)
    assert result["created"] == 0
    assert result["updated"] == 0
    assert result["total"] == 0


def test_ingest_all_calls_each_source(scope, override_provider):
    override_provider("accounts", "get_audit_events", lambda scope, **kw: [])
    override_provider("tenants", "get_tenant_audit_events", lambda scope, **kw: [])
    override_provider("warehouse", "get_warehouse_audit_events", lambda scope, **kw: [])
    override_provider("suppliers", "get_audit_events", lambda scope, **kw: [])
    override_provider("procurement", "get_procurement_activity", lambda scope, **kw: [])
    override_provider("inventory", "get_reconciliation_reports", lambda scope, **kw: [])
    override_provider("sales", "get_sales_audit_events", lambda scope, **kw: [])
    result = activity_ingest.ingest_all(scope, actor=scope.actor)
    assert set(result.keys()) == {"accounts", "tenants", "warehouse", "suppliers", "procurement", "inventory", "sales"}