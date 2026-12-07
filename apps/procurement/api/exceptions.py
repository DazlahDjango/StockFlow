from rest_framework import status

from apps.common.api.exception_registry import register_exception_map
from apps.procurement.exceptions import (
    ApprovalConflictError,
    ApprovalNotFoundError,
    GoodsReceiptConflictError,
    GoodsReceiptNotFoundError,
    ProcurementApprovalError,
    ProcurementConflict,
    ProcurementDomainError,
    ProcurementIntegrationError,
    ProcurementNotFound,
    ProcurementPermissionDenied,
    ProcurementReconciliationError,
    ProcurementReceiptError,
    ProcurementSequenceError,
    ProcurementSettingsError,
    ProcurementStateError,
    ProcurementValidationError,
    PurchaseOrderConflictError,
    PurchaseOrderNotFoundError,
    PurchaseOrderStateTransitionError,
    PurchaseRequestConflictError,
    PurchaseRequestNotFoundError,
    PurchaseRequestStateTransitionError,
    ReceiptLineConflictError,
    ReceiptLineNotFoundError,
    SequenceConflictError,
    SequenceNotFoundError,
    SupplierReferenceConflictError,
    SupplierReferenceNotFoundError,
)


__all__ = ["PROCUREMENT_EXCEPTION_STATUS_MAP", "register_procurement_exceptions"]


PROCUREMENT_EXCEPTION_STATUS_MAP = {
    ProcurementValidationError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ProcurementPermissionDenied: status.HTTP_403_FORBIDDEN,
    ProcurementNotFound: status.HTTP_404_NOT_FOUND,
    ProcurementConflict: status.HTTP_409_CONFLICT,
    ProcurementStateError: status.HTTP_409_CONFLICT,
    ProcurementApprovalError: status.HTTP_409_CONFLICT,
    ProcurementSequenceError: status.HTTP_409_CONFLICT,
    ProcurementReceiptError: status.HTTP_409_CONFLICT,
    ProcurementReconciliationError: status.HTTP_409_CONFLICT,
    ProcurementIntegrationError: status.HTTP_502_BAD_GATEWAY,
    ProcurementSettingsError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    PurchaseRequestNotFoundError: status.HTTP_404_NOT_FOUND,
    PurchaseRequestConflictError: status.HTTP_409_CONFLICT,
    PurchaseRequestStateTransitionError: status.HTTP_409_CONFLICT,
    PurchaseOrderNotFoundError: status.HTTP_404_NOT_FOUND,
    PurchaseOrderConflictError: status.HTTP_409_CONFLICT,
    PurchaseOrderStateTransitionError: status.HTTP_409_CONFLICT,
    ApprovalNotFoundError: status.HTTP_404_NOT_FOUND,
    ApprovalConflictError: status.HTTP_409_CONFLICT,
    GoodsReceiptNotFoundError: status.HTTP_404_NOT_FOUND,
    GoodsReceiptConflictError: status.HTTP_409_CONFLICT,
    ReceiptLineNotFoundError: status.HTTP_404_NOT_FOUND,
    ReceiptLineConflictError: status.HTTP_409_CONFLICT,
    SequenceNotFoundError: status.HTTP_404_NOT_FOUND,
    SequenceConflictError: status.HTTP_409_CONFLICT,
    SupplierReferenceNotFoundError: status.HTTP_404_NOT_FOUND,
    SupplierReferenceConflictError: status.HTTP_409_CONFLICT,
    ProcurementDomainError: status.HTTP_400_BAD_REQUEST,
}


def register_procurement_exceptions():
    register_exception_map(PROCUREMENT_EXCEPTION_STATUS_MAP)