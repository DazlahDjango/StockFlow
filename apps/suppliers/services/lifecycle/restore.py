# apps/suppliers/services/lifecycle/restore.py

from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.exceptions import SupplierArchivedError, SupplierRestoreConflictError
from apps.suppliers.models import Supplier
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_update_supplier

__all__ = ["restore_supplier"]


def restore_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    if supplier is None:
        raise SupplierArchivedError(details={"reason": "supplier_missing"})
    if supplier.status != SupplierStatus.ARCHIVED and not supplier.is_deleted:
        raise SupplierArchivedError(details={"reason": "not_archived", "status": supplier.status})
    conflicting = Supplier.objects.for_tenant(context.tenant).active().with_code(supplier.code).exclude(pk=supplier.pk)
    if conflicting.exists():
        raise SupplierRestoreConflictError(details={"reason": "code_conflict", "code": supplier.code})
    before = build_supplier_snapshot(supplier)
    supplier.status = SupplierStatus.DRAFT
    supplier.archived_at = None
    supplier.is_deleted = False
    supplier.deleted_at = None
    supplier.deleted_by = None
    supplier.updated_by = getattr(context.actor, "user", None)
    supplier.save(update_fields=["status", "archived_at", "is_deleted", "deleted_at", "deleted_by", "updated_by", "updated_at"])
    SupplierAudit.record_supplier(
        supplier=supplier,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.RESTORED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return supplier