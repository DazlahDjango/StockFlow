from rest_framework import status
from rest_framework.exceptions import APIException, PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from apps.accounts.exceptions import AccountError
from apps.common.exceptions import ConflictError, ConcurrencyError, DomainError, InsufficientStock, InvalidStateTransition, PermissionDeniedError, ResourceNotFound, TenantContextMissing, TenantMismatch
from apps.inventory.exceptions import AdjustmentAlreadyPostedError, AdjustmentNotFoundError, AdjustmentStateError, BalanceConcurrencyError, BalanceNotFoundError, CountAlreadyPostedError, CountNotFoundError, CountStateError, IdempotencyConflictError, InsufficientAvailableStockError, InsufficientStockError, InventoryPermissionDenied, InventoryTenantMismatch, MovementImmutableError, MovementReferenceError, MovementTypeDirectionMismatchError, ReasonInactiveError, ReasonMovementTypeMismatchError, ReasonNotFoundError, ReconciliationDriftError, ReferenceAlreadyClaimedError, ReferenceNotFoundError, ReservationExistsError, ReservationExpiredError, ReservationInactiveError, ReservationNotFoundError, TransferNotFoundError, TransferSameWarehouseError, TransferStateError

__all__ = ["inventory_exception_handler", "InventoryAPIException", "error_envelope"]


class InventoryAPIException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Inventory operation failed."
    default_code = "inventory_error"


_ERROR_MAP = {
    InventoryTenantMismatch: (status.HTTP_403_FORBIDDEN, "tenant_access_denied"),
    TenantMismatch: (status.HTTP_403_FORBIDDEN, "tenant_access_denied"),
    TenantContextMissing: (status.HTTP_400_BAD_REQUEST, "tenant_context_missing"),
    InventoryPermissionDenied: (status.HTTP_403_FORBIDDEN, "permission_denied"),
    PermissionDeniedError: (status.HTTP_403_FORBIDDEN, "permission_denied"),
    MovementImmutableError: (status.HTTP_409_CONFLICT, "movement_immutable"),
    MovementTypeDirectionMismatchError: (status.HTTP_400_BAD_REQUEST, "movement_type_direction_mismatch"),
    MovementReferenceError: (status.HTTP_400_BAD_REQUEST, "movement_reference_invalid"),
    InsufficientStockError: (status.HTTP_409_CONFLICT, "insufficient_stock"),
    InsufficientAvailableStockError: (status.HTTP_409_CONFLICT, "insufficient_available_stock"),
    InsufficientStock: (status.HTTP_409_CONFLICT, "insufficient_stock"),
    BalanceNotFoundError: (status.HTTP_404_NOT_FOUND, "balance_not_found"),
    BalanceConcurrencyError: (status.HTTP_409_CONFLICT, "balance_concurrency"),
    ConcurrencyError: (status.HTTP_409_CONFLICT, "concurrency_error"),
    ReservationNotFoundError: (status.HTTP_404_NOT_FOUND, "reservation_not_found"),
    ReservationExistsError: (status.HTTP_409_CONFLICT, "reservation_exists"),
    ReservationInactiveError: (status.HTTP_409_CONFLICT, "reservation_inactive"),
    ReservationExpiredError: (status.HTTP_409_CONFLICT, "reservation_expired"),
    TransferNotFoundError: (status.HTTP_404_NOT_FOUND, "transfer_not_found"),
    TransferStateError: (status.HTTP_409_CONFLICT, "transfer_state_invalid"),
    TransferSameWarehouseError: (status.HTTP_400_BAD_REQUEST, "transfer_same_warehouse"),
    AdjustmentNotFoundError: (status.HTTP_404_NOT_FOUND, "adjustment_not_found"),
    AdjustmentStateError: (status.HTTP_409_CONFLICT, "adjustment_state_invalid"),
    AdjustmentAlreadyPostedError: (status.HTTP_409_CONFLICT, "adjustment_already_posted"),
    CountNotFoundError: (status.HTTP_404_NOT_FOUND, "count_not_found"),
    CountStateError: (status.HTTP_409_CONFLICT, "count_state_invalid"),
    CountAlreadyPostedError: (status.HTTP_409_CONFLICT, "count_already_posted"),
    ReasonNotFoundError: (status.HTTP_404_NOT_FOUND, "reason_not_found"),
    ReasonInactiveError: (status.HTTP_409_CONFLICT, "reason_inactive"),
    ReasonMovementTypeMismatchError: (status.HTTP_400_BAD_REQUEST, "reason_movement_type_mismatch"),
    ReferenceNotFoundError: (status.HTTP_404_NOT_FOUND, "reference_not_found"),
    ReferenceAlreadyClaimedError: (status.HTTP_409_CONFLICT, "reference_already_claimed"),
    IdempotencyConflictError: (status.HTTP_409_CONFLICT, "idempotency_conflict"),
    ReconciliationDriftError: (status.HTTP_409_CONFLICT, "reconciliation_drift"),
    ResourceNotFound: (status.HTTP_404_NOT_FOUND, "not_found"),
    InvalidStateTransition: (status.HTTP_409_CONFLICT, "invalid_state_transition"),
    ConflictError: (status.HTTP_409_CONFLICT, "conflict"),
    DomainError: (status.HTTP_400_BAD_REQUEST, "domain_error"),
}


def _status_and_code(exc):
    for klass, value in _ERROR_MAP.items():
        if isinstance(exc, klass):
            return value
    return (status.HTTP_400_BAD_REQUEST, getattr(exc, "code", "domain_error"))


def _payload(exc, status_code, code):
    return {"success": False, "error": {"code": code, "message": getattr(exc, "message", None) or str(exc), "details": getattr(exc, "details", {}) or {}}, "status_code": status_code}


def inventory_exception_handler(exc, context):
    if isinstance(exc, AccountError):
        return Response(_payload(exc, exc.status_code, exc.code), status=exc.status_code)
    if isinstance(exc, DomainError):
        status_code, code = _status_and_code(exc)
        return Response(_payload(exc, status_code, code), status=status_code)
    if isinstance(exc, PermissionDenied):
        return Response({"success": False, "error": {"code": exc.get_codes(), "message": str(exc.detail), "details": {}}, "status_code": status.HTTP_403_FORBIDDEN}, status=status.HTTP_403_FORBIDDEN)
    if isinstance(exc, ValidationError):
        return Response({"success": False, "error": {"code": "validation_error", "message": "Validation failed.", "details": exc.detail}, "status_code": status.HTTP_400_BAD_REQUEST}, status=status.HTTP_400_BAD_REQUEST)
    return drf_exception_handler(exc, context)


def error_envelope(code, message, details=None, status_code=status.HTTP_400_BAD_REQUEST):
    return {"success": False, "error": {"code": code, "message": message, "details": details or {}}, "status_code": status_code}