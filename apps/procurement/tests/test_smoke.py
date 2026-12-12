from apps.procurement.models import Approval, GoodsReceipt, GoodsReceiptLine, PurchaseOrder, PurchaseOrderLine, PurchaseRequest, PurchaseRequestLine, Sequence, SupplierOrderReference


def test_purchase_request_factory(purchase_request):
    assert purchase_request.pk is not None
    assert purchase_request.tenant_id is not None
    assert purchase_request.is_deleted is False
    assert purchase_request.status == "draft"


def test_purchase_request_line_factory(purchase_request):
    line = purchase_request.lines.first()
    assert line is not None
    assert line.purchase_request_id == purchase_request.pk
    assert line.product_sku == "SKU-PRO-0001"


def test_purchase_order_factory(purchase_order):
    assert purchase_order.pk is not None
    assert purchase_order.tenant_id is not None
    assert purchase_order.status == "draft"


def test_purchase_order_line_factory(purchase_order):
    line = purchase_order.lines.first()
    assert line is not None
    assert line.purchase_order_id == purchase_order.pk
    assert line.received_quantity == 0


def test_goods_receipt_factory(goods_receipt):
    assert goods_receipt.pk is not None
    assert goods_receipt.status == "draft"
    assert goods_receipt.purchase_order_id is not None


def test_goods_receipt_line_factory(goods_receipt):
    line = goods_receipt.lines.first()
    assert line is not None
    assert line.goods_receipt_id == goods_receipt.pk
    assert line.status == "draft"


def test_sequence_factory(db):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory()
    assert seq.pk is not None
    assert seq.is_active is True


def test_supplier_order_reference_factory(db):
    from apps.procurement.tests.factories import SupplierOrderReferenceFactory
    ref = SupplierOrderReferenceFactory()
    assert ref.pk is not None
    assert ref.status == "active"


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk
    assert PurchaseRequest.objects.for_tenant(tenant_a).count() == 0
    assert PurchaseOrder.objects.for_tenant(tenant_a).count() == 0
    assert GoodsReceipt.objects.for_tenant(tenant_a).count() == 0
    assert Approval.objects.for_tenant(tenant_a).count() == 0
    assert Sequence.objects.for_tenant(tenant_a).count() == 0
    assert SupplierOrderReference.objects.for_tenant(tenant_a).count() == 0