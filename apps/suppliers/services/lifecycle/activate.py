# apps/suppliers/services/lifecycle/activate.py

from apps.suppliers.constants import SupplierAuditAction, SupplierStatus
from apps.suppliers.services.lifecycle.transitions import transition_supplier_status
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = ["activate_supplier"]


def activate_supplier(*, context, supplier, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    return transition_supplier_status(
        context=context,
        supplier=supplier,
        target_status=SupplierStatus.ACTIVE,
        event_code=SupplierAuditAction.ACTIVATED,
        metadata=metadata,
        request=request,
    )