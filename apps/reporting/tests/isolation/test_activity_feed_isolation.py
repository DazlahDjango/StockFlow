# apps/reporting/tests/isolation/test_activity_feed_isolation.py
import pytest

from apps.reporting.models import ActivityFeedEntry
from apps.reporting.services.activity import activity_feed_service, activity_ingest
from apps.reporting.tests.factories import ActivityFeedEntryFactory

__all__ = []


def test_activity_feed_isolated_by_tenant(scope, other_scope, tenant, other_tenant):
    ActivityFeedEntryFactory(tenant=tenant)
    ActivityFeedEntryFactory(tenant=other_tenant)
    own = list(ActivityFeedEntry.objects.for_scope(scope).values_list("tenant_id", flat=True))
    other = list(ActivityFeedEntry.objects.for_scope(other_scope).values_list("tenant_id", flat=True))
    assert all(t == tenant.pk for t in own)
    assert all(t == other_tenant.pk for t in other)


def test_unread_count_tenant_scoped(scope, tenant, other_tenant):
    ActivityFeedEntryFactory(tenant=tenant, is_read=False)
    ActivityFeedEntryFactory(tenant=other_tenant, is_read=False)
    assert activity_feed_service.unread_count(scope) == 1


def test_mark_read_cross_tenant_entry_returns_none(scope, other_tenant):
    other = ActivityFeedEntryFactory(tenant=other_tenant, is_read=False)
    result = activity_feed_service.mark_read(scope, other.pk, actor=scope.actor)
    assert result is None
    other.refresh_from_db()
    assert other.is_read is False


def test_activity_ingest_never_leaks_other_tenant(scope, tenant, other_tenant):
    """Ingesting from accounts should only create entries for the current tenant."""
    from apps.common.models import AuditEvent
    from apps.common.constants import AuditAction
    AuditEvent.objects.create(
        tenant=tenant, action=AuditAction.CREATE,
        target_type="accounts.user", target_id="1",
    )
    AuditEvent.objects.create(
        tenant=other_tenant, action=AuditAction.CREATE,
        target_type="accounts.user", target_id="2",
    )
    activity_ingest.ingest_from_accounts(scope, actor=scope.actor)
    created = list(ActivityFeedEntry.objects.for_scope(scope))
    assert all(e.tenant_id == tenant.pk for e in created)
    assert ActivityFeedEntry.objects.filter(tenant=other_tenant).count() == 0