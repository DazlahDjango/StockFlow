from apps.procurement.api.permissions.base import ProcurementBasePermission

__all__ = [
    "CanViewPurchaseOrder",
    "CanCreatePurchaseOrder",
    "CanEditPurchaseOrder",
    "CanSubmitPurchaseOrder",
    "CanApprovePurchaseOrder",
    "CanRejectPurchaseOrder",
    "CanCancelPurchaseOrder",
    "CanClosePurchaseOrder",
    "CanExportPurchaseOrder",
]


class CanViewPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.view"
    code = "cannot_view_purchase_order"
    message = "You do not have permission to view purchase orders."


class CanCreatePurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.create"
    code = "cannot_create_purchase_order"
    message = "You do not have permission to create purchase orders."


class CanEditPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.edit"
    code = "cannot_edit_purchase_order"
    message = "You do not have permission to edit purchase orders."


class CanSubmitPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.submit"
    code = "cannot_submit_purchase_order"
    message = "You do not have permission to submit purchase orders."


class CanApprovePurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.approve"
    code = "cannot_approve_purchase_order"
    message = "You do not have permission to approve purchase orders."


class CanRejectPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.reject"
    code = "cannot_reject_purchase_order"
    message = "You do not have permission to reject purchase orders."


class CanCancelPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.cancel"
    code = "cannot_cancel_purchase_order"
    message = "You do not have permission to cancel purchase orders."


class CanClosePurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.close"
    code = "cannot_close_purchase_order"
    message = "You do not have permission to close purchase orders."


class CanExportPurchaseOrder(ProcurementBasePermission):
    required_permission = "procurement.order.export"
    code = "cannot_export_purchase_order"
    message = "You do not have permission to export purchase orders."