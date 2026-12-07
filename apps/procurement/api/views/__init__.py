from apps.procurement.api.views.approval import ApprovalDetailView, ApprovalListView, ApprovalDecisionView
from apps.procurement.api.views.goods_receipt import (
    GoodsReceiptCancelView,
    GoodsReceiptDetailView,
    GoodsReceiptListView,
    GoodsReceiptPostView,
    GoodsReceiptReverseView,
)
from apps.procurement.api.views.purchase_order import (
    PurchaseOrderApproveView,
    PurchaseOrderCancelView,
    PurchaseOrderCloseView,
    PurchaseOrderDetailView,
    PurchaseOrderListView,
    PurchaseOrderRejectView,
    PurchaseOrderSubmitView,
)
from apps.procurement.api.views.purchase_request import (
    PurchaseRequestCancelView,
    PurchaseRequestConvertView,
    PurchaseRequestDetailView,
    PurchaseRequestListView,
    PurchaseRequestSubmitView,
)
from apps.procurement.api.views.sequence import SequenceDetailView, SequenceListView, SequenceResetView
from apps.procurement.api.views.supplier_order_reference import (
    SupplierOrderReferenceDetailView,
    SupplierOrderReferenceListView,
)

__all__ = [
    "ApprovalDecisionView",
    "ApprovalDetailView",
    "ApprovalListView",
    "GoodsReceiptCancelView",
    "GoodsReceiptDetailView",
    "GoodsReceiptListView",
    "GoodsReceiptPostView",
    "GoodsReceiptReverseView",
    "PurchaseOrderApproveView",
    "PurchaseOrderCancelView",
    "PurchaseOrderCloseView",
    "PurchaseOrderDetailView",
    "PurchaseOrderListView",
    "PurchaseOrderRejectView",
    "PurchaseOrderSubmitView",
    "PurchaseRequestCancelView",
    "PurchaseRequestConvertView",
    "PurchaseRequestDetailView",
    "PurchaseRequestListView",
    "PurchaseRequestSubmitView",
    "SequenceDetailView",
    "SequenceListView",
    "SequenceResetView",
    "SupplierOrderReferenceDetailView",
    "SupplierOrderReferenceListView",
]