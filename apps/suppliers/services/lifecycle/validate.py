# apps/suppliers/services/lifecycle/validate.py

from apps.suppliers.constants import SUPPLIER_STATUS_TRANSITIONS, SupplierStatus
from apps.suppliers.exceptions import SupplierInactiveError, SupplierStateTransitionError

__all__ = ["validate_supplier_status_transition", "validate_blocked_flag"]


def validate_supplier_status_transition(supplier, target_status):
    if supplier is None:
        raise SupplierInactiveError(details={"reason": "supplier_missing"})
    if target_status not in SupplierStatus.values:
        raise SupplierStateTransitionError(details={"reason": "unknown_target_status", "target_status": target_status})
    allowed = SUPPLIER_STATUS_TRANSITIONS.get(supplier.status, frozenset())
    if target_status not in allowed:
        raise SupplierStateTransitionError(
            details={
                "reason": "transition_not_allowed",
                "from_status": supplier.status,
                "to_status": target_status,
                "allowed": sorted(allowed),
            }
        )
    return target_status


def validate_blocked_flag(supplier, *, blocked):
    if supplier is None:
        raise SupplierInactiveError(details={"reason": "supplier_missing"})
    if bool(supplier.is_blocked_for_procurement) == bool(blocked):
        return blocked
    return blocked