# apps/reporting/services/activity/activity_feed_service.py
from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone

from apps.reporting.models import ActivityFeedEntry, AuditActivityEntry
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import reporting as reporting_data

__all__ = [
    "list_entries",
    "get_entry",
    "list_audit_entries",
    "mark_read",
    "mark_all_read",
    "unread_count",
    "summary",
    "prune",
    "delete_entry",
]


def list_entries(scope, *, source=None, days=None, limit=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    return reporting_data.get_activity_feed_entries(scope, source=source, days=days, limit=limit)


def get_entry(scope, entry_id):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    return ActivityFeedEntry.objects.for_scope(scope).filter(pk=entry_id).first()


def list_audit_entries(scope, *, source=None, days=None, limit=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    return reporting_data.get_audit_activity_entries(scope, source=source, days=days, limit=limit)


@transaction.atomic
def mark_read(scope, entry_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    entry = ActivityFeedEntry.objects.for_scope(scope).filter(pk=entry_id).first()
    if entry is None:
        return None
    if not entry.is_read:
        entry.is_read = True
        entry.read_at = timezone.now()
        entry.save(update_fields=["is_read", "read_at", "updated_at"])
        ReportingAudit.record_activity_feed_entry(
            entry=entry,
            actor=actor,
            tenant=scope.tenant,
            event_code="reporting.activity_feed_entry_marked_read",
        )
    return entry


@transaction.atomic
def mark_all_read(scope, *, actor=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    updated = ActivityFeedEntry.objects.for_scope(scope).filter(is_read=False).update(
        is_read=True,
        read_at=timezone.now(),
    )
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_marked_read",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="all",
        metadata={"updated": updated},
    )
    return updated


def unread_count(scope):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    return ActivityFeedEntry.objects.for_scope(scope).filter(is_read=False).count()


def summary(scope, *, days=30):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(current_actor(), scope)
    qs = reporting_data.get_activity_feed_entries(scope, days=days)
    if isinstance(qs, QuerySet):
        total = qs.count()
        entries = list(qs)
    else:
        entries = list(qs)
        total = len(entries)
    by_source = {}
    by_action = {}
    for entry in entries:
        by_source[entry.source] = by_source.get(entry.source, 0) + 1
        by_action[entry.action] = by_action.get(entry.action, 0) + 1
    return {
        "total": total,
        "unread": sum(1 for e in entries if not e.is_read),
        "by_source": [{"source": k, "count": v} for k, v in sorted(by_source.items(), key=lambda kv: -kv[1])],
        "by_action": [{"action": k, "count": v} for k, v in sorted(by_action.items(), key=lambda kv: -kv[1])],
    }


@transaction.atomic
def prune(scope, *, before=None, actor=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    qs = ActivityFeedEntry.objects.for_scope(scope)
    if before is not None:
        qs = qs.filter(occurred_at__lt=before)
    count = qs.count()
    qs.delete()
    ReportingAudit.record(
        event_code="reporting.activity_feed_pruned",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="pruned",
        metadata={"rows": count, "before": before.isoformat() if before else None},
    )
    return count


@transaction.atomic
def delete_entry(scope, entry_id, *, actor=None):
    ReportingGuard.assert_scope(scope)
    ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    entry = ActivityFeedEntry.objects.for_scope(scope).filter(pk=entry_id).first()
    if entry is None:
        return False
    entry.soft_delete(by=(actor.user if hasattr(actor, "user") else None))
    ReportingAudit.record_activity_feed_entry(
        entry=entry,
        actor=actor,
        tenant=scope.tenant,
        event_code="reporting.activity_feed_entry_deleted",
    )
    return True