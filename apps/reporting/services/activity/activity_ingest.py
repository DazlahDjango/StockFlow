# apps/reporting/services/activity/activity_ingest.py
from django.db import transaction
from django.utils import timezone

from apps.reporting.models import ActivityFeedEntry
from apps.reporting.services._context import current_actor
from apps.reporting.services.access.guard import ReportingGuard
from apps.reporting.services.audit import ReportingAudit
from apps.reporting.services.data import accounts as accounts_data
from apps.reporting.services.data import inventory as inventory_data
from apps.reporting.services.data import procurement as procurement_data
from apps.reporting.services.data import sales as sales_data
from apps.reporting.services.data import suppliers as suppliers_data
from apps.reporting.services.data import tenants as tenants_data
from apps.reporting.services.data import warehouse as warehouse_data

__all__ = [
    "ingest_from_accounts",
    "ingest_from_tenants",
    "ingest_from_warehouse",
    "ingest_from_suppliers",
    "ingest_from_procurement",
    "ingest_from_inventory",
    "ingest_from_sales",
    "ingest_all",
]


def _persist(scope, *, source, action, target_type, target_id, actor, occurred_at, summary="", metadata=None, source_event_id=""):
    if occurred_at is None:
        occurred_at = timezone.now()
    return ActivityFeedEntry.objects.update_or_create(
        tenant=scope.tenant,
        source=source,
        source_event_id=source_event_id,
        defaults={
            "action": action,
            "target_type": target_type,
            "target_id": str(target_id),
            "actor": actor,
            "occurred_at": occurred_at,
            "summary": summary or "",
            "metadata": metadata or None,
            "is_deleted": False,
        },
    )


def _serialize_event(event, *, source, target_type_fallback=""):
    metadata = event.metadata or {}
    return {
        "source": source,
        "action": str(event.action or ""),
        "target_type": str(getattr(event, "target_type", "") or target_type_fallback),
        "target_id": str(getattr(event, "target_id", "") or ""),
        "actor": getattr(event, "actor", None),
        "occurred_at": getattr(event, "created_at", None),
        "summary": "",
        "metadata": metadata,
        "source_event_id": str(getattr(event, "id", "") or ""),
    }


def _ingest_audit_events(scope, events, *, source, target_type_fallback=""):
    created = 0
    updated = 0
    for event in events:
        payload = _serialize_event(event, source=source, target_type_fallback=target_type_fallback)
        _, was_created = _persist(scope, **payload)
        if was_created:
            created += 1
        else:
            updated += 1
    return {"created": created, "updated": updated, "total": created + updated}


@transaction.atomic
def ingest_from_accounts(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = accounts_data.get_audit_events(scope, since=None)[:limit]
    result = _ingest_audit_events(scope, events, source="accounts", target_type_fallback="accounts")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="accounts",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_tenants(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = tenants_data.get_tenant_audit_events(scope)[:limit]
    result = _ingest_audit_events(scope, events, source="tenants", target_type_fallback="tenants")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="tenants",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_warehouse(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = warehouse_data.get_warehouse_audit_events(scope)[:limit]
    result = _ingest_audit_events(scope, events, source="warehouse", target_type_fallback="warehouse")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="warehouse",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_suppliers(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = suppliers_data.get_audit_events(scope)[:limit]
    result = _ingest_audit_events(scope, events, source="suppliers", target_type_fallback="suppliers")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="suppliers",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_procurement(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = procurement_data.get_procurement_activity(scope, days=days, limit=limit)
    result = _ingest_audit_events(scope, events, source="procurement", target_type_fallback="procurement")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="procurement",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_inventory(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = inventory_data.get_reconciliation_reports(scope, days=days)[:limit]
    result = _ingest_audit_events(scope, events, source="inventory", target_type_fallback="inventory")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="inventory",
        metadata=result,
    )
    return result


@transaction.atomic
def ingest_from_sales(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    events = sales_data.get_sales_audit_events(scope)[:limit]
    result = _ingest_audit_events(scope, events, source="sales", target_type_fallback="sales")
    ReportingAudit.record(
        event_code="reporting.activity_feed_entry_created",
        actor=actor,
        tenant=scope.tenant,
        target_type=ReportingAudit.TARGET_ACTIVITY_FEED,
        target_id="sales",
        metadata=result,
    )
    return result


def ingest_all(scope, *, days=30, limit=500, actor=None, system: bool = False):
    ReportingGuard.assert_scope(scope)
    if not system:
        ReportingGuard.assert_actor_can_view(actor or current_actor(), scope)
    return {
        "accounts": ingest_from_accounts(scope, days=days, limit=limit, actor=actor, system=system),
        "tenants": ingest_from_tenants(scope, days=days, limit=limit, actor=actor, system=system),
        "warehouse": ingest_from_warehouse(scope, days=days, limit=limit, actor=actor, system=system),
        "suppliers": ingest_from_suppliers(scope, days=days, limit=limit, actor=actor, system=system),
        "procurement": ingest_from_procurement(scope, days=days, limit=limit, actor=actor, system=system),
        "inventory": ingest_from_inventory(scope, days=days, limit=limit, actor=actor, system=system),
        "sales": ingest_from_sales(scope, days=days, limit=limit, actor=actor, system=system),
    }