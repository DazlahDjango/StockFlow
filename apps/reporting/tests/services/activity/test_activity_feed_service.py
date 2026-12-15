# apps/reporting/tests/services/activity/test_activity_feed_service.py
from datetime import timedelta

from django.utils import timezone

from apps.reporting.models import ActivityFeedEntry
from apps.reporting.services.activity import activity_feed_service
from apps.reporting.tests.factories import ActivityFeedEntryFactory

__all__ = []


def test_list_entries_empty(scope, override_provider):
    override_provider("reporting", "get_activity_feed_entries", lambda scope, **kw: ActivityFeedEntry.objects.none())
    entries = activity_feed_service.list_entries(scope)
    assert list(entries) == []


def test_list_entries_returns_entries(scope, tenant, override_provider):
    entry = ActivityFeedEntryFactory(tenant=tenant, source="accounts", action="user_created")
    override_provider(
        "reporting", "get_activity_feed_entries",
        lambda scope, **kw: ActivityFeedEntry.objects.for_scope(scope),
    )
    entries = list(activity_feed_service.list_entries(scope))
    assert any(e.pk == entry.pk for e in entries)


def test_mark_read_sets_flag(scope, tenant):
    entry = ActivityFeedEntryFactory(tenant=tenant, is_read=False, read_at=None)
    activity_feed_service.mark_read(scope, entry.pk, actor=scope.actor)
    entry.refresh_from_db()
    assert entry.is_read is True
    assert entry.read_at is not None


def test_mark_read_unknown_entry_returns_none(scope):
    result = activity_feed_service.mark_read(scope, 999999, actor=scope.actor)
    assert result is None


def test_mark_all_read(scope, tenant):
    ActivityFeedEntryFactory(tenant=tenant, is_read=False)
    ActivityFeedEntryFactory(tenant=tenant, is_read=False)
    activity_feed_service.mark_all_read(scope, actor=scope.actor)
    assert ActivityFeedEntry.objects.for_scope(scope).filter(is_read=False).count() == 0


def test_unread_count(scope, tenant):
    ActivityFeedEntryFactory(tenant=tenant, is_read=False)
    ActivityFeedEntryFactory(tenant=tenant, is_read=True)
    assert activity_feed_service.unread_count(scope) == 1


def test_prune_before_cutoff(scope, tenant):
    entry = ActivityFeedEntryFactory(tenant=tenant, occurred_at=timezone.now() - timedelta(days=400))
    activity_feed_service.prune(scope, before=timezone.now() - timedelta(days=30), actor=scope.actor)
    assert not ActivityFeedEntry.objects.for_scope(scope).filter(pk=entry.pk).exists()


def test_delete_entry_soft_deletes(scope, tenant):
    entry = ActivityFeedEntryFactory(tenant=tenant)
    result = activity_feed_service.delete_entry(scope, entry.pk, actor=scope.actor)
    assert result is True
    entry.refresh_from_db()
    assert entry.is_deleted is True