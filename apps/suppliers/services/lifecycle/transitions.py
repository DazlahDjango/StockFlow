# apps/suppliers/services/lifecycle/transitions.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import SUPPLIER_STATUS_TRANSITIONS, SupplierAuditAction, SupplierStatus
from apps.suppliers.exceptions import SupplierInactiveError, SupplierStateTransitionError
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.lifecycle.validate import validate_supplier_status_transition

__all__ = ["can_transition", "resolve_target_status", "transition_supplier_status"]


def can_transition(supplier, target_status):
    if supplier is None or target_status is None:
        return False
    return target_status in SUPPLIER_STATUS_TRANSITIONS.get(supplier.status, frozenset())


def resolve_target_status(current_status, action):
    if current_status is None:
        return None
    mapping = {
        "activate": SupplierStatus.ACTIVE,
        "deactivate": SupplierStatus.INACTIVE,
        "block": SupplierStatus.BLOCKED,
        "unblock": SupplierStatus.ACTIVE,
        "archive": SupplierStatus.ARCHIVED,
        "restore": SupplierStatus.DRAFT,
    }
    return mapping.get(action)


@transaction.atomic
def transition_supplier_status(*, context, supplier, target_status, event_code, metadata=None, request=None, extra=None):
    if supplier is None:
        raise SupplierInactiveError(details={"reason": "supplier_missing"})
    validate_supplier_status_transition(supplier, target_status)
    before = build_supplier_snapshot(supplier)
    supplier.status = target_status
    if target_status == SupplierStatus.ACTIVE:
        supplier.activated_at = timezone.now()
        supplier.blocked_at = None
        supplier.is_blocked_for_procurement = False
    elif target_status == SupplierStatus.BLOCKED:
        supplier.blocked_at = timezone.now()
        supplier.is_blocked_for_procurement = True
    elif target_status == SupplierStatus.ARCHIVED:
        supplier.archived_at = timezone.now()
    supplier.updated_by = getattr(context.actor, "user", None) if context is not None else None
    supplier.save(update_fields=["status", "activated_at", "blocked_at", "archived_at", "is_blocked_for_procurement", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None) if context is not None else None,
        tenant=context.tenant if context is not None else supplier.tenant,
        event_code=event_code,
        before=before,
        metadata={**(metadata or {}), **(extra or {})},
        request=request if request is not None else (context.request if context is not None else None),
    )
    return supplier