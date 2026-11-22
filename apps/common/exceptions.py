class DomainError(Exception):
    code = "domain_error"
    default_message = "A domain error occurred."

    def __init__(self, message=None, *, details=None):
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)


class BusinessRuleViolation(DomainError):
    code = "business_rule_violation"
    default_message = "A business rule was violated."


class InvalidStateTransition(BusinessRuleViolation):
    code = "invalid_state_transition"
    default_message = "The requested state transition is not allowed."


class InsufficientStock(BusinessRuleViolation):
    code = "insufficient_stock"
    default_message = "Insufficient stock for this operation."


class TenantContextMissing(DomainError):
    code = "tenant_context_missing"
    default_message = "Tenant context is required for this operation."


class TenantMismatch(DomainError):
    code = "tenant_mismatch"
    default_message = "The record does not belong to the active tenant."


class PermissionDeniedError(DomainError):
    code = "permission_denied"
    default_message = "You do not have permission to perform this action."


class ResourceNotFound(DomainError):
    code = "not_found"
    default_message = "The requested resource was not found."


class ConflictError(DomainError):
    code = "conflict"
    default_message = "The operation conflicts with the current state."


class ConcurrencyError(DomainError):
    code = "concurrency_error"
    default_message = "The record was modified concurrently. Please retry."