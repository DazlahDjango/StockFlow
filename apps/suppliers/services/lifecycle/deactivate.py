# apps/suppliers/services/lifecycle/deactivate.py

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.services.lifecycle.transitions import transition_supplier_status
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = ["deactivate_supplier"]


def deactivate_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    return transition_supplier_status(
        context=context,
        supplier=supplier,
        target_status=SupplierStatus.INACTIVE,
        event_code=SupplierAuditAction.DEACTIVATED,
        metadata=metadata,
        request=request,
    )