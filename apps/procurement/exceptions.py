from apps.common.exceptions import BusinessRuleViolation, ConflictError, DomainError, InvalidStateTransition, PermissionDeniedError, ResourceNotFound

__all__ = [
    "ApprovalConflictError",
    "ApprovalNotFoundError",
    "GoodsReceiptConflictError",
    "GoodsReceiptNotFoundError",
    "ProcurementApprovalError",
    "ProcurementConflict",
    "ProcurementDomainError",
    "ProcurementIntegrationError",
    "ProcurementNotFound",
    "ProcurementPermissionDenied",
    "ProcurementReconciliationError",
    "ProcurementReceiptError",
    "ProcurementSequenceError",
    "ProcurementSettingsError",
    "ProcurementStateError",
    "ProcurementValidationError",
    "PurchaseOrderConflictError",
    "PurchaseOrderNotFoundError",
    "PurchaseOrderStateTransitionError",
    "PurchaseRequestConflictError",
    "PurchaseRequestNotFoundError",
    "PurchaseRequestStateTransitionError",
    "ReceiptLineConflictError",
    "ReceiptLineNotFoundError",
    "SequenceConflictError",
    "SequenceNotFoundError",
    "SupplierReferenceConflictError",
    "SupplierReferenceNotFoundError",
]


class ProcurementDomainError(DomainError):
    code = "procurement_domain_error"
    default_message = "Procurement domain error."


class ProcurementValidationError(ProcurementDomainError, BusinessRuleViolation):
    code = "procurement_validation_error"
    default_message = "Procurement input is invalid."


class ProcurementPermissionDenied(ProcurementDomainError, PermissionDeniedError):
    code = "procurement_permission_denied"
    default_message = "You do not have permission to perform this procurement action."


class ProcurementNotFound(ProcurementDomainError, ResourceNotFound):
    code = "procurement_not_found"
    default_message = "Procurement resource not found."


class ProcurementConflict(ProcurementDomainError, ConflictError):
    code = "procurement_conflict"
    default_message = "Procurement operation conflicts with current state."


class ProcurementStateError(ProcurementDomainError, InvalidStateTransition):
    code = "procurement_state_error"
    default_message = "Procurement record is not in a valid state for this operation."


class ProcurementApprovalError(ProcurementStateError):
    code = "procurement_approval_error"
    default_message = "Procurement approval operation is not permitted."


class ProcurementSequenceError(ProcurementConflict):
    code = "procurement_sequence_error"
    default_message = "Procurement sequence operation failed."


class ProcurementReceiptError(ProcurementStateError):
    code = "procurement_receipt_error"
    default_message = "Procurement goods receipt operation is not permitted."


class ProcurementReconciliationError(ProcurementConflict):
    code = "procurement_reconciliation_error"
    default_message = "Procurement reconciliation failed."


class ProcurementIntegrationError(ProcurementDomainError, BusinessRuleViolation):
    code = "procurement_integration_error"
    default_message = "Procurement integration with a dependent domain failed."


class ProcurementSettingsError(ProcurementValidationError):
    code = "procurement_settings_error"
    default_message = "Procurement settings are invalid."


class PurchaseRequestNotFoundError(ProcurementNotFound):
    code = "purchase_request_not_found"
    default_message = "Purchase request not found."


class PurchaseRequestConflictError(ProcurementConflict):
    code = "purchase_request_conflict"
    default_message = "Purchase request conflicts with an existing record."


class PurchaseRequestStateTransitionError(ProcurementStateError):
    code = "purchase_request_state_transition_invalid"
    default_message = "Invalid purchase request state transition."


class PurchaseOrderNotFoundError(ProcurementNotFound):
    code = "purchase_order_not_found"
    default_message = "Purchase order not found."


class PurchaseOrderConflictError(ProcurementConflict):
    code = "purchase_order_conflict"
    default_message = "Purchase order conflicts with an existing record."


class PurchaseOrderStateTransitionError(ProcurementStateError):
    code = "purchase_order_state_transition_invalid"
    default_message = "Invalid purchase order state transition."


class ApprovalNotFoundError(ProcurementNotFound):
    code = "approval_not_found"
    default_message = "Approval record not found."


class ApprovalConflictError(ProcurementConflict):
    code = "approval_conflict"
    default_message = "Approval record conflicts with an existing record."


class GoodsReceiptNotFoundError(ProcurementNotFound):
    code = "goods_receipt_not_found"
    default_message = "Goods receipt not found."


class GoodsReceiptConflictError(ProcurementConflict):
    code = "goods_receipt_conflict"
    default_message = "Goods receipt conflicts with an existing record."


class ReceiptLineNotFoundError(ProcurementNotFound):
    code = "receipt_line_not_found"
    default_message = "Goods receipt line not found."


class ReceiptLineConflictError(ProcurementConflict):
    code = "receipt_line_conflict"
    default_message = "Goods receipt line conflicts with an existing record."


class SequenceNotFoundError(ProcurementNotFound):
    code = "sequence_not_found"
    default_message = "Procurement sequence not found."


class SequenceConflictError(ProcurementConflict):
    code = "sequence_conflict"
    default_message = "Procurement sequence conflicts with an existing record."


class SupplierReferenceNotFoundError(ProcurementNotFound):
    code = "supplier_reference_not_found"
    default_message = "Supplier order reference not found."


class SupplierReferenceConflictError(ProcurementConflict):
    code = "supplier_reference_conflict"
    default_message = "Supplier order reference conflicts with an existing record."