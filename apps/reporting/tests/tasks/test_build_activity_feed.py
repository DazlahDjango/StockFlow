# apps/reporting/tests/tasks/test_build_activity_feed.py
from apps.reporting.models import ActivityFeedEntry
from apps.reporting.tasks.activity.build_activity_feed import build_activity_feed

__all__ = []


def test_build_activity_feed_ingests_events(tenant_for_task, override_provider):
    from types import SimpleNamespace
    from django.utils import timezone
    event = SimpleNamespace(
        id=1, action="create", target_type="accounts.user", target_id="1",
        actor=None, created_at=timezone.now(), metadata={},
    )
    override_provider("accounts", "get_audit_events", lambda scope, **kw: [event])
    override_provider("tenants", "get_tenant_audit_events", lambda scope, **kw: [])
    override_provider("warehouse", "get_warehouse_audit_events", lambda scope, **kw: [])
    override_provider("suppliers", "get_audit_events", lambda scope, **kw: [])
    override_provider("procurement", "get_procurement_activity", lambda scope, **kw: [])
    override_provider("inventory", "get_reconciliation_reports", lambda scope, **kw: [])
    override_provider("sales", "get_sales_audit_events", lambda scope, **kw: [])
    result = build_activity_feed.apply(args=(str(tenant_for_task.pk),))
    assert "accounts" in result.result
    assert result.result["accounts"]["created"] == 1
    assert ActivityFeedEntry.objects.filter(tenant=tenant_for_task).count() == 1