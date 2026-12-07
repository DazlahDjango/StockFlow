# apps/suppliers/services/lifecycle/block.py

from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.services.lifecycle.transitions import transition_supplier_status
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = ["block_supplier"]


def block_supplier(*, context, supplier, reason=None, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    if supplier.status == SupplierStatus.ACTIVE:
        transition_supplier_status(
            context=context,
            supplier=supplier,
            target_status=SupplierStatus.BLOCKED,
            event_code=SupplierAuditAction.BLOCKED,
            metadata=metadata,
            request=request,
        )
    else:
        supplier.status = SupplierStatus.BLOCKED
        supplier.is_blocked_for_procurement = True
        supplier.blocked_at = timezone.now()
        supplier.updated_by = getattr(context.actor, "user", None)
        supplier.save(update_fields=["status", "is_blocked_for_procurement", "blocked_at", "updated_by", "updated_at"])
        from apps.suppliers.services.audit.supplier_audit import SupplierAudit
        SupplierAudit.record_supplier(
            supplier=supplier,
            actor=getattr(context.actor, "user", None),
            tenant=context.tenant,
            event_code=SupplierAuditAction.BLOCKED,
            metadata=metadata,
            request=request or context.request,
        )
    if reason is not None:
        supplier.blocked_reason = str(reason).strip()
        supplier.save(update_fields=["blocked_reason", "updated_at"])
    return supplier