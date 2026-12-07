from apps.procurement.api.permissions.base import ProcurementBasePermission

__all__ = [
    "CanViewGoodsReceipt",
    "CanCreateGoodsReceipt",
    "CanEditGoodsReceipt",
    "CanPostGoodsReceipt",
    "CanCancelGoodsReceipt",
    "CanReverseGoodsReceipt",
]


class CanViewGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.view"
    code = "cannot_view_goods_receipt"
    message = "You do not have permission to view goods receipts."


class CanCreateGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.create"
    code = "cannot_create_goods_receipt"
    message = "You do not have permission to create goods receipts."


class CanEditGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.edit"
    code = "cannot_edit_goods_receipt"
    message = "You do not have permission to edit goods receipts."


class CanPostGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.post"
    code = "cannot_post_goods_receipt"
    message = "You do not have permission to post goods receipts."


class CanCancelGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.cancel"
    code = "cannot_cancel_goods_receipt"
    message = "You do not have permission to cancel goods receipts."


class CanReverseGoodsReceipt(ProcurementBasePermission):
    required_permission = "procurement.receipt.reverse"
    code = "cannot_reverse_goods_receipt"
    message = "You do not have permission to reverse goods receipts."