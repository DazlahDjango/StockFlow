from django.urls import path

from apps.procurement.api.views.approval import ApprovalDecisionView, ApprovalDetailView, ApprovalListView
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

app_name = "procurement"

procurement_urlpatterns = [
    path("requests/", PurchaseRequestListView.as_view(), name="purchase-request-list"),
    path("requests/<uuid:request_id>/", PurchaseRequestDetailView.as_view(), name="purchase-request-detail"),
    path("requests/<uuid:request_id>/submit/", PurchaseRequestSubmitView.as_view(), name="purchase-request-submit"),
    path("requests/<uuid:request_id>/cancel/", PurchaseRequestCancelView.as_view(), name="purchase-request-cancel"),
    path("requests/<uuid:request_id>/convert/", PurchaseRequestConvertView.as_view(), name="purchase-request-convert"),

    path("orders/", PurchaseOrderListView.as_view(), name="purchase-order-list"),
    path("orders/<uuid:order_id>/", PurchaseOrderDetailView.as_view(), name="purchase-order-detail"),
    path("orders/<uuid:order_id>/submit/", PurchaseOrderSubmitView.as_view(), name="purchase-order-submit"),
    path("orders/<uuid:order_id>/approve/", PurchaseOrderApproveView.as_view(), name="purchase-order-approve"),
    path("orders/<uuid:order_id>/reject/", PurchaseOrderRejectView.as_view(), name="purchase-order-reject"),
    path("orders/<uuid:order_id>/cancel/", PurchaseOrderCancelView.as_view(), name="purchase-order-cancel"),
    path("orders/<uuid:order_id>/close/", PurchaseOrderCloseView.as_view(), name="purchase-order-close"),

    path("receipts/", GoodsReceiptListView.as_view(), name="goods-receipt-list"),
    path("receipts/<uuid:receipt_id>/", GoodsReceiptDetailView.as_view(), name="goods-receipt-detail"),
    path("receipts/<uuid:receipt_id>/post/", GoodsReceiptPostView.as_view(), name="goods-receipt-post"),
    path("receipts/<uuid:receipt_id>/cancel/", GoodsReceiptCancelView.as_view(), name="goods-receipt-cancel"),
    path("receipts/<uuid:receipt_id>/reverse/", GoodsReceiptReverseView.as_view(), name="goods-receipt-reverse"),

    path("approvals/", ApprovalListView.as_view(), name="approval-list"),
    path("approvals/<uuid:approval_id>/", ApprovalDetailView.as_view(), name="approval-detail"),
    path("approvals/<uuid:approval_id>/decide/", ApprovalDecisionView.as_view(), name="approval-decide"),

    path("sequences/", SequenceListView.as_view(), name="sequence-list"),
    path("sequences/<uuid:sequence_id>/", SequenceDetailView.as_view(), name="sequence-detail"),
    path("sequences/<uuid:sequence_id>/reset/", SequenceResetView.as_view(), name="sequence-reset"),

    path("supplier-references/", SupplierOrderReferenceListView.as_view(), name="supplier-reference-list"),
    path("supplier-references/<uuid:reference_id>/", SupplierOrderReferenceDetailView.as_view(), name="supplier-reference-detail"),
]