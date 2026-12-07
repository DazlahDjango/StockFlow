from apps.procurement.api.permissions.base import ProcurementBasePermission

__all__ = [
    "CanViewPurchaseRequest",
    "CanCreatePurchaseRequest",
    "CanEditPurchaseRequest",
    "CanSubmitPurchaseRequest",
    "CanCancelPurchaseRequest",
    "CanApprovePurchaseRequest",
    "CanConvertPurchaseRequest",
]


class CanViewPurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.view"
    code = "cannot_view_purchase_request"
    message = "You do not have permission to view purchase requests."


class CanCreatePurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.create"
    code = "cannot_create_purchase_request"
    message = "You do not have permission to create purchase requests."


class CanEditPurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.edit"
    code = "cannot_edit_purchase_request"
    message = "You do not have permission to edit purchase requests."


class CanSubmitPurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.submit"
    code = "cannot_submit_purchase_request"
    message = "You do not have permission to submit purchase requests."


class CanCancelPurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.cancel"
    code = "cannot_cancel_purchase_request"
    message = "You do not have permission to cancel purchase requests."


class CanApprovePurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.approve"
    code = "cannot_approve_purchase_request"
    message = "You do not have permission to approve purchase requests."


class CanConvertPurchaseRequest(ProcurementBasePermission):
    required_permission = "procurement.request.convert"
    code = "cannot_convert_purchase_request"
    message = "You do not have permission to convert purchase requests."