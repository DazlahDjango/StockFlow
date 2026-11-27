from apps.common.exceptions import BusinessRuleViolation, ConflictError, ConcurrencyError, DomainError, InsufficientStock, InvalidStateTransition, ResourceNotFound, TenantMismatch


class InventoryError(DomainError):
    code = "inventory_error"
    default_message = "Inventory operation failed."


class InventoryTenantMismatch(TenantMismatch):
    code = "inventory_tenant_mismatch"
    default_message = "The inventory record does not belong to the active tenant."


class InventoryPermissionDenied(InventoryError):
    code = "inventory_permission_denied"
    default_message = "You do not have permission to perform this inventory action."


class MovementError(InventoryError):
    code = "movement_error"
    default_message = "Stock movement failed."


class MovementImmutableError(MovementError, BusinessRuleViolation):
    code = "movement_immutable"
    default_message = "Stock movements are immutable once persisted."


class MovementTypeDirectionMismatchError(MovementError, BusinessRuleViolation):
    code = "movement_type_direction_mismatch"
    default_message = "Movement type and direction are inconsistent."


class MovementReferenceError(MovementError):
    code = "movement_reference_invalid"
    default_message = "Invalid movement reference."


class BalanceError(InventoryError):
    code = "balance_error"
    default_message = "Stock balance operation failed."


class BalanceNotFoundError(BalanceError, ResourceNotFound):
    code = "balance_not_found"
    default_message = "Stock balance not found."


class InsufficientStockError(InsufficientStock):
    code = "insufficient_stock"
    default_message = "Insufficient stock on hand."


class InsufficientAvailableStockError(InsufficientStock):
    code = "insufficient_available_stock"
    default_message = "Insufficient available stock."


class BalanceConcurrencyError(BalanceError, ConcurrencyError):
    code = "balance_concurrency"
    default_message = "Concurrent stock update detected; retry the operation."


class ReservationError(InventoryError):
    code = "reservation_error"
    default_message = "Stock reservation operation failed."


class ReservationNotFoundError(ReservationError, ResourceNotFound):
    code = "reservation_not_found"
    default_message = "Stock reservation not found."


class ReservationExistsError(ReservationError, ConflictError):
    code = "reservation_exists"
    default_message = "A reservation already exists for this reference."


class ReservationInactiveError(ReservationError, BusinessRuleViolation):
    code = "reservation_inactive"
    default_message = "Reservation is not active."


class ReservationExpiredError(ReservationInactiveError):
    code = "reservation_expired"
    default_message = "Reservation has expired."


class TransferError(InventoryError):
    code = "transfer_error"
    default_message = "Stock transfer operation failed."


class TransferNotFoundError(TransferError, ResourceNotFound):
    code = "transfer_not_found"
    default_message = "Stock transfer not found."


class TransferStateError(TransferError, InvalidStateTransition):
    code = "transfer_state_invalid"
    default_message = "Stock transfer is not in a valid state for this action."


class TransferSameWarehouseError(TransferError, BusinessRuleViolation):
    code = "transfer_same_warehouse"
    default_message = "Source and destination warehouses must differ."


class AdjustmentError(InventoryError):
    code = "adjustment_error"
    default_message = "Stock adjustment operation failed."


class AdjustmentNotFoundError(AdjustmentError, ResourceNotFound):
    code = "adjustment_not_found"
    default_message = "Stock adjustment not found."


class AdjustmentStateError(AdjustmentError, InvalidStateTransition):
    code = "adjustment_state_invalid"
    default_message = "Stock adjustment is not in a valid state for this action."


class AdjustmentAlreadyPostedError(AdjustmentError, BusinessRuleViolation):
    code = "adjustment_already_posted"
    default_message = "Stock adjustment has already been posted."


class CountError(InventoryError):
    code = "count_error"
    default_message = "Stock count operation failed."


class CountNotFoundError(CountError, ResourceNotFound):
    code = "count_not_found"
    default_message = "Stock count not found."


class CountStateError(CountError, InvalidStateTransition):
    code = "count_state_invalid"
    default_message = "Stock count is not in a valid state for this action."


class CountAlreadyPostedError(CountError, BusinessRuleViolation):
    code = "count_already_posted"
    default_message = "Stock count has already been posted."


class ReasonError(InventoryError):
    code = "reason_error"
    default_message = "Stock movement reason operation failed."


class ReasonNotFoundError(ReasonError, ResourceNotFound):
    code = "reason_not_found"
    default_message = "Stock movement reason not found."


class ReasonInactiveError(ReasonError, BusinessRuleViolation):
    code = "reason_inactive"
    default_message = "Stock movement reason is inactive."


class ReasonMovementTypeMismatchError(ReasonError, BusinessRuleViolation):
    code = "reason_movement_type_mismatch"
    default_message = "Stock movement reason does not match the movement type."


class ReferenceError(InventoryError):
    code = "reference_error"
    default_message = "Movement reference operation failed."


class ReferenceNotFoundError(ReferenceError, ResourceNotFound):
    code = "reference_not_found"
    default_message = "Movement reference not found."


class ReferenceAlreadyClaimedError(ReferenceError, ConflictError):
    code = "reference_already_claimed"
    default_message = "Movement reference has already been claimed."


class IdempotencyConflictError(ReferenceError, ConflictError):
    code = "idempotency_conflict"
    default_message = "An operation with this idempotency key already exists."


class ReconciliationError(InventoryError):
    code = "reconciliation_error"
    default_message = "Reconciliation failed."


class ReconciliationDriftError(ReconciliationError, BusinessRuleViolation):
    code = "reconciliation_drift"
    default_message = "Balance drift detected against the ledger."