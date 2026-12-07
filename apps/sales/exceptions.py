# apps/sales/exceptions.py

from apps.common.exceptions import DomainError


class SalesError(DomainError):
    default_code = "sales_error"


class SalesValidationError(SalesError):
    default_code = "sales_validation_error"


class SalesNotFound(SalesError):
    default_code = "sales_not_found"


class SalesConflict(SalesError):
    default_code = "sales_conflict"


class SalesPermissionDenied(SalesError):
    default_code = "sales_permission_denied"


class SalesStateError(SalesError):
    default_code = "sales_state_error"


class SalesPolicyError(SalesError):
    default_code = "sales_policy_error"


class SalesIntegrationError(SalesError):
    default_code = "sales_integration_error"


class SalesConcurrencyError(SalesError):
    default_code = "sales_concurrency_error"


class SalesQuotaExceeded(SalesError):
    default_code = "sales_quota_exceeded"


class SalesIdempotencyError(SalesError):
    default_code = "sales_idempotency_error"


class OrderNotFound(SalesNotFound):
    default_code = "sales_order_not_found"


class OrderLineNotFound(SalesNotFound):
    default_code = "sales_order_line_not_found"


class ReservationNotFound(SalesNotFound):
    default_code = "sales_reservation_not_found"


class FulfilmentNotFound(SalesNotFound):
    default_code = "sales_fulfilment_not_found"


class DispatchNotFound(SalesNotFound):
    default_code = "sales_dispatch_not_found"


class CancellationNotFound(SalesNotFound):
    default_code = "sales_cancellation_not_found"


class ReturnNotFound(SalesNotFound):
    default_code = "sales_return_not_found"


class ReturnLineNotFound(SalesNotFound):
    default_code = "sales_return_line_not_found"


class CustomerNotFound(SalesNotFound):
    default_code = "sales_customer_not_found"


class CustomerContactNotFound(SalesNotFound):
    default_code = "sales_customer_contact_not_found"


class SalesPolicyNotFound(SalesNotFound):
    default_code = "sales_policy_not_found"


class SalesSequenceNotFound(SalesNotFound):
    default_code = "sales_sequence_not_found"


class OrderNotMutable(SalesStateError):
    default_code = "sales_order_not_mutable"


class OrderNotCancellable(SalesStateError):
    default_code = "sales_order_not_cancellable"


class OrderAlreadyExists(SalesConflict):
    default_code = "sales_order_already_exists"


class OrderApprovalRequired(SalesStateError):
    default_code = "sales_order_approval_required"


class OrderApprovalRejected(SalesStateError):
    default_code = "sales_order_approval_rejected"


class OrderOnHold(SalesStateError):
    default_code = "sales_order_on_hold"


class OrderExpired(SalesStateError):
    default_code = "sales_order_expired"


class OrderNotReservable(SalesStateError):
    default_code = "sales_order_not_reservable"


class OrderNotFulfillable(SalesStateError):
    default_code = "sales_order_not_fulfillable"


class OrderNotDispatchable(SalesStateError):
    default_code = "sales_order_not_dispatchable"


class InvalidStatusTransition(SalesStateError):
    default_code = "sales_invalid_status_transition"


class InsufficientAvailability(SalesConflict):
    default_code = "sales_insufficient_availability"


class InsufficientReservation(SalesConflict):
    default_code = "sales_insufficient_reservation"


class InsufficientReturnableQuantity(SalesConflict):
    default_code = "sales_insufficient_returnable_quantity"


class ReservationExpired(SalesStateError):
    default_code = "sales_reservation_expired"


class ReservationAlreadyReleased(SalesStateError):
    default_code = "sales_reservation_already_released"


class ReservationConsumed(SalesStateError):
    default_code = "sales_reservation_consumed"


class FulfilmentNotMutable(SalesStateError):
    default_code = "sales_fulfilment_not_mutable"


class FulfilmentAlreadyCompleted(SalesStateError):
    default_code = "sales_fulfilment_already_completed"


class DispatchNotMutable(SalesStateError):
    default_code = "sales_dispatch_not_mutable"


class DispatchAlreadyCompleted(SalesStateError):
    default_code = "sales_dispatch_already_completed"


class CancellationAlreadyResolved(SalesStateError):
    default_code = "sales_cancellation_already_resolved"


class ReturnNotMutable(SalesStateError):
    default_code = "sales_return_not_mutable"


class ReturnNotApprovable(SalesStateError):
    default_code = "sales_return_not_approvable"


class ReturnWindowExpired(SalesStateError):
    default_code = "sales_return_window_expired"


class ReturnDispositionInvalid(SalesStateError):
    default_code = "sales_return_disposition_invalid"


class CustomerBlacklisted(SalesStateError):
    default_code = "sales_customer_blacklisted"


class CustomerNotActive(SalesStateError):
    default_code = "sales_customer_not_active"


class CustomerCreditExceeded(SalesConflict):
    default_code = "sales_customer_credit_exceeded"


class PriceOverrideNotAllowed(SalesPermissionDenied):
    default_code = "sales_price_override_not_allowed"


class DiscountOverrideNotAllowed(SalesPermissionDenied):
    default_code = "sales_discount_override_not_allowed"


class WarehouseScopeViolation(SalesPermissionDenied):
    default_code = "sales_warehouse_scope_violation"


class PolicyNotAllowed(SalesPolicyError):
    default_code = "sales_policy_not_allowed"


class PolicyMissing(SalesPolicyError):
    default_code = "sales_policy_missing"


class ConfigurationInvalid(SalesPolicyError):
    default_code = "sales_configuration_invalid"


class ConcurrencyConflict(SalesConcurrencyError):
    default_code = "sales_concurrency_conflict"


class IdempotencyConflict(SalesIdempotencyError):
    default_code = "sales_idempotency_conflict"


class QuotaExceeded(SalesQuotaExceeded):
    default_code = "sales_quota_exceeded"


class InventoryIntegrationError(SalesIntegrationError):
    default_code = "sales_inventory_integration_error"


class CatalogIntegrationError(SalesIntegrationError):
    default_code = "sales_catalog_integration_error"


class WarehouseIntegrationError(SalesIntegrationError):
    default_code = "sales_warehouse_integration_error"


class AuditIntegrationError(SalesIntegrationError):
    default_code = "sales_audit_integration_error"