from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.procurement.exceptions import ProcurementPermissionDenied

__all__ = ["ProcurementAssertions"]


class ProcurementAssertions:
    @staticmethod
    def assert_tenant(actor, tenant_id):
        AccountAssertions.assert_same_tenant(actor, tenant_id)
        return actor

    @staticmethod
    def assert_policy(actor, policy_code, *, target_user_id=None):
        return AccountAssertions.assert_policy(actor, policy_code, target_user_id=target_user_id)

    @staticmethod
    def assert_request_in_tenant(actor, request):
        if request is None:
            raise ProcurementPermissionDenied("Purchase request is required.")
        AccountAssertions.assert_same_tenant(actor, request.tenant_id)
        return actor

    @staticmethod
    def assert_request_line_in_tenant(actor, line):
        if line is None:
            raise ProcurementPermissionDenied("Purchase request line is required.")
        AccountAssertions.assert_same_tenant(actor, line.tenant_id)
        return actor

    @staticmethod
    def assert_order_in_tenant(actor, order):
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        AccountAssertions.assert_same_tenant(actor, order.tenant_id)
        return actor

    @staticmethod
    def assert_order_line_in_tenant(actor, line):
        if line is None:
            raise ProcurementPermissionDenied("Purchase order line is required.")
        AccountAssertions.assert_same_tenant(actor, line.tenant_id)
        return actor

    @staticmethod
    def assert_receipt_in_tenant(actor, receipt):
        if receipt is None:
            raise ProcurementPermissionDenied("Goods receipt is required.")
        AccountAssertions.assert_same_tenant(actor, receipt.tenant_id)
        return actor

    @staticmethod
    def assert_receipt_line_in_tenant(actor, line):
        if line is None:
            raise ProcurementPermissionDenied("Goods receipt line is required.")
        AccountAssertions.assert_same_tenant(actor, line.tenant_id)
        return actor

    @staticmethod
    def assert_approval_in_tenant(actor, approval):
        if approval is None:
            raise ProcurementPermissionDenied("Approval record is required.")
        AccountAssertions.assert_same_tenant(actor, approval.tenant_id)
        return actor

    @staticmethod
    def assert_sequence_in_tenant(actor, sequence):
        if sequence is None:
            raise ProcurementPermissionDenied("Sequence record is required.")
        AccountAssertions.assert_same_tenant(actor, sequence.tenant_id)
        return actor

    @staticmethod
    def assert_supplier_reference_in_tenant(actor, reference):
        if reference is None:
            raise ProcurementPermissionDenied("Supplier order reference is required.")
        AccountAssertions.assert_same_tenant(actor, reference.tenant_id)
        return actor

    @staticmethod
    def assert_settings_in_tenant(actor, settings):
        if settings is None:
            raise ProcurementPermissionDenied("Procurement settings are required.")
        AccountAssertions.assert_same_tenant(actor, settings.tenant_id)
        return actor

    @staticmethod
    def assert_order_line_belongs_to_order(actor, order_line, order):
        if order_line is None:
            raise ProcurementPermissionDenied("Purchase order line is required.")
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        if order_line.purchase_order_id != order.pk:
            raise ProcurementPermissionDenied("Order line does not belong to the target purchase order.")
        AccountAssertions.assert_same_tenant(actor, order_line.tenant_id)
        AccountAssertions.assert_same_tenant(actor, order.tenant_id)
        return actor

    @staticmethod
    def assert_receipt_line_belongs_to_receipt(actor, receipt_line, receipt):
        if receipt_line is None:
            raise ProcurementPermissionDenied("Goods receipt line is required.")
        if receipt is None:
            raise ProcurementPermissionDenied("Goods receipt is required.")
        if receipt_line.goods_receipt_id != receipt.pk:
            raise ProcurementPermissionDenied("Receipt line does not belong to the target goods receipt.")
        AccountAssertions.assert_same_tenant(actor, receipt_line.tenant_id)
        AccountAssertions.assert_same_tenant(actor, receipt.tenant_id)
        return actor

    @staticmethod
    def assert_receipt_line_belongs_to_order_line(actor, receipt_line, order_line):
        if receipt_line is None:
            raise ProcurementPermissionDenied("Goods receipt line is required.")
        if order_line is None:
            raise ProcurementPermissionDenied("Purchase order line is required.")
        if receipt_line.purchase_order_line_id != order_line.pk:
            raise ProcurementPermissionDenied("Receipt line does not reference the target purchase order line.")
        AccountAssertions.assert_same_tenant(actor, receipt_line.tenant_id)
        AccountAssertions.assert_same_tenant(actor, order_line.tenant_id)
        return actor

    @staticmethod
    def assert_request_mutable(request):
        from apps.procurement.constants import PurchaseRequestStatus
        if request is None:
            raise ProcurementPermissionDenied("Purchase request is required.")
        if request.status not in (PurchaseRequestStatus.DRAFT,):
            raise ProcurementPermissionDenied("Purchase request is not mutable in its current status.")

    @staticmethod
    def assert_order_mutable(order):
        from apps.procurement.constants import PurchaseOrderStatus
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        if order.status not in (PurchaseOrderStatus.DRAFT,):
            raise ProcurementPermissionDenied("Purchase order is not mutable in its current status.")

    @staticmethod
    def assert_receipt_mutable(receipt):
        from apps.procurement.constants import GoodsReceiptStatus
        if receipt is None:
            raise ProcurementPermissionDenied("Goods receipt is required.")
        if receipt.status not in (GoodsReceiptStatus.DRAFT,):
            raise ProcurementPermissionDenied("Goods receipt is not mutable in its current status.")

    @staticmethod
    def assert_receipt_postable(receipt):
        from apps.procurement.constants import GoodsReceiptStatus
        if receipt is None:
            raise ProcurementPermissionDenied("Goods receipt is required.")
        if receipt.status not in (GoodsReceiptStatus.DRAFT, GoodsReceiptStatus.PARTIALLY_POSTED):
            raise ProcurementPermissionDenied("Goods receipt is not postable in its current status.")

    @staticmethod
    def assert_receipt_reversible(receipt):
        from apps.procurement.constants import GoodsReceiptStatus
        if receipt is None:
            raise ProcurementPermissionDenied("Goods receipt is required.")
        if receipt.status not in (GoodsReceiptStatus.POSTED, GoodsReceiptStatus.PARTIALLY_POSTED):
            raise ProcurementPermissionDenied("Goods receipt is not reversible in its current status.")

    @staticmethod
    def assert_request_convertible(request):
        from apps.procurement.constants import PurchaseRequestStatus
        if request is None:
            raise ProcurementPermissionDenied("Purchase request is required.")
        if request.status != PurchaseRequestStatus.APPROVED:
            raise ProcurementPermissionDenied("Only approved purchase requests may be converted.")
        if request.converted_order_id is not None:
            raise ProcurementPermissionDenied("Purchase request has already been converted.")

    @staticmethod
    def assert_order_receivable(order):
        from apps.procurement.constants import PurchaseOrderStatus
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        if order.status not in (PurchaseOrderStatus.APPROVED, PurchaseOrderStatus.PARTIALLY_RECEIVED):
            raise ProcurementPermissionDenied("Purchase order is not receivable in its current status.")

    @staticmethod
    def assert_order_cancellable(order):
        from apps.procurement.constants import PurchaseOrderStatus
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        if order.status in (PurchaseOrderStatus.CANCELLED, PurchaseOrderStatus.CLOSED, PurchaseOrderStatus.FULLY_RECEIVED):
            raise ProcurementPermissionDenied("Purchase order is not cancellable in its current status.")

    @staticmethod
    def assert_order_closable(order):
        from apps.procurement.constants import PurchaseOrderStatus
        if order is None:
            raise ProcurementPermissionDenied("Purchase order is required.")
        if order.status not in (
            PurchaseOrderStatus.APPROVED,
            PurchaseOrderStatus.PARTIALLY_RECEIVED,
            PurchaseOrderStatus.FULLY_RECEIVED,
        ):
            raise ProcurementPermissionDenied("Purchase order is not closable in its current status.")

    @staticmethod
    def assert_approval_pending(approval):
        from apps.procurement.constants import ApprovalStatus
        if approval is None:
            raise ProcurementPermissionDenied("Approval record is required.")
        if approval.status != ApprovalStatus.PENDING:
            raise ProcurementPermissionDenied("Approval record is not pending.")

    @staticmethod
    def assert_approval_target_matches(approval, target_type, target_id):
        if approval is None:
            raise ProcurementPermissionDenied("Approval record is required.")
        if approval.target_type != target_type or str(approval.target_id) != str(target_id):
            raise ProcurementPermissionDenied("Approval record does not match the target.")

    @staticmethod
    def assert_receipt_quantity_within_outstanding(receipt_line_quantity, order_line):
        from decimal import Decimal
        if order_line is None:
            raise ProcurementPermissionDenied("Purchase order line is required.")
        if receipt_line_quantity is None:
            raise ProcurementPermissionDenied("Receipt line quantity is required.")
        outstanding = order_line.quantity - order_line.received_quantity
        if Decimal(receipt_line_quantity) > Decimal(outstanding):
            raise ProcurementPermissionDenied("Receipt line quantity exceeds outstanding order quantity.")

    @staticmethod
    def assert_receipt_quantity_within_tolerance(receipt_line_quantity, order_line, tolerance_percent):
        from decimal import Decimal
        if order_line is None:
            raise ProcurementPermissionDenied("Purchase order line is required.")
        if receipt_line_quantity is None:
            raise ProcurementPermissionDenied("Receipt line quantity is required.")
        outstanding = order_line.quantity - order_line.received_quantity
        tolerance = (Decimal(order_line.quantity) * Decimal(tolerance_percent or 0)) / Decimal(100)
        if Decimal(receipt_line_quantity) > (Decimal(outstanding) + tolerance):
            raise ProcurementPermissionDenied("Receipt line quantity exceeds outstanding order quantity and tolerance.")

    @staticmethod
    def assert_sequence_active(sequence):
        if sequence is None:
            raise ProcurementPermissionDenied("Sequence record is required.")
        if not sequence.is_active:
            raise ProcurementPermissionDenied("Sequence is not active.")