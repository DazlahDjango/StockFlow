# apps/suppliers/services/lifecycle/unblock.py

from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.services.lifecycle.transitions import transition_supplier_status
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = ["unblock_supplier"]


def unblock_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if supplier.status == SupplierStatus.BLOCKED:
        transition_supplier_status(
            context=context,
            supplier=supplier,
            target_status=SupplierStatus.ACTIVE,
            event_code=SupplierAuditAction.UNBLOCKED,
            metadata=metadata,
            request=request,
        )
    else:
        supplier.is_blocked_for_procurement = False
        supplier.blocked_at = None
        supplier.blocked_reason = ""
        supplier.updated_by = getattr(context.actor, "user", None)
        supplier.save(update_fields=["is_blocked_for_procurement", "blocked_at", "blocked_reason", "updated_by", "updated_at"])
        from apps.suppliers.services.audit.supplier_audit import SupplierAudit
        SupplierAudit.record_supplier(
            supplier=supplier,
            actor=getattr(context.actor, "user", None),
            tenant=context.tenant,
            event_code=SupplierAuditAction.UNBLOCKED,
            metadata=metadata,
            request=request or context.request,
        )
    return supplier