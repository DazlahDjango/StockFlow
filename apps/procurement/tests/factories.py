import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.catalog.models import Product
from apps.procurement.constants import (
    ApprovalStatus,
    ApprovalTargetType,
    GoodsReceiptStatus,
    PurchaseOrderPriority,
    PurchaseOrderStatus,
    PurchaseRequestStatus,
    ReceiptLineStatus,
    SequenceResetPolicy,
    SequenceScope,
    SupplierOrderReferenceStatus,
)
from apps.procurement.models import Approval, GoodsReceipt, GoodsReceiptLine, PurchaseOrder, PurchaseOrderLine, PurchaseRequest, PurchaseRequestLine, Sequence, SupplierOrderReference
from apps.suppliers.models import Supplier
from apps.tenants.models import Tenant, TenantMembership
from apps.warehouse.models import Warehouse, WarehouseSettings
from apps.warehouse.constants import WarehouseStatus


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"procurement-user{n}@test.local")
    username = factory.Sequence(lambda n: f"procurement_user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_active = True
    is_email_verified = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", None)
        user = model_class(*args, **kwargs)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"procurement-tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "tenant_admin"
    status = "active"
    is_active = True


class WarehouseFactory(DjangoModelFactory):
    class Meta:
        model = Warehouse

    tenant = factory.SubFactory(TenantFactory)
    code = factory.Sequence(lambda n: f"WH-P-{n:04d}")
    slug = factory.Sequence(lambda n: f"procurement-warehouse-{n}")
    name = factory.Sequence(lambda n: f"Procurement Warehouse {n}")
    status = WarehouseStatus.ACTIVE
    metadata = factory.LazyFunction(dict)


class WarehouseSettingsFactory(DjangoModelFactory):
    class Meta:
        model = WarehouseSettings

    tenant = factory.LazyAttribute(lambda o: o.warehouse.tenant)
    warehouse = factory.SubFactory(WarehouseFactory)


class SupplierFactory(DjangoModelFactory):
    class Meta:
        model = Supplier

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Supplier {n}")
    slug = factory.Sequence(lambda n: f"supplier-{n}")
    status = "active"


class ProductFactory(DjangoModelFactory):
    class Meta:
        model = Product

    tenant = factory.SubFactory(TenantFactory)
    sku = factory.Sequence(lambda n: f"SKU-P-{n:04d}")
    slug = factory.Sequence(lambda n: f"sku-p-{n:04d}")
    name = factory.Sequence(lambda n: f"Procurement Product {n}")
    status = "active"
    is_purchasable = True
    is_stock_tracked = True


class PurchaseRequestFactory(DjangoModelFactory):
    class Meta:
        model = PurchaseRequest

    tenant = factory.LazyAttribute(lambda o: o.requested_by.tenant if hasattr(o.requested_by, "tenant") else None)
    reference = factory.Sequence(lambda n: f"PR-{n:06d}")
    title = factory.Faker("sentence", nb_words=4)
    status = PurchaseRequestStatus.DRAFT
    currency = "KES"


class PurchaseRequestLineFactory(DjangoModelFactory):
    class Meta:
        model = PurchaseRequestLine

    tenant = factory.LazyAttribute(lambda o: o.purchase_request.tenant)
    purchase_request = factory.SubFactory(PurchaseRequestFactory)
    quantity = 10
    estimated_unit_price = 100
    line_total = 1000
    position = factory.Sequence(lambda n: n + 1)


class PurchaseOrderFactory(DjangoModelFactory):
    class Meta:
        model = PurchaseOrder

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    reference = factory.Sequence(lambda n: f"PO-{n:06d}")
    status = PurchaseOrderStatus.DRAFT
    priority = PurchaseOrderPriority.NORMAL
    supplier = factory.SubFactory(SupplierFactory)
    destination_warehouse = factory.SubFactory(WarehouseFactory)
    currency = "KES"


class PurchaseOrderLineFactory(DjangoModelFactory):
    class Meta:
        model = PurchaseOrderLine

    tenant = factory.LazyAttribute(lambda o: o.purchase_order.tenant)
    purchase_order = factory.SubFactory(PurchaseOrderFactory)
    quantity = 10
    received_quantity = 0
    unit_price = 100
    discount_percent = 0
    tax_percent = 0
    line_total = 1000
    position = factory.Sequence(lambda n: n + 1)


class ApprovalFactory(DjangoModelFactory):
    class Meta:
        model = Approval

    tenant = factory.LazyAttribute(lambda o: o.target_tenant)
    target_type = ApprovalTargetType.PURCHASE_ORDER
    target_id = factory.Sequence(lambda n: str(n))
    step_order = 1
    status = ApprovalStatus.PENDING
    target_tenant = factory.SubFactory(TenantFactory)


class GoodsReceiptFactory(DjangoModelFactory):
    class Meta:
        model = GoodsReceipt

    tenant = factory.LazyAttribute(lambda o: o.purchase_order.tenant)
    reference = factory.Sequence(lambda n: f"GR-{n:06d}")
    status = GoodsReceiptStatus.DRAFT
    purchase_order = factory.SubFactory(PurchaseOrderFactory)
    supplier = factory.LazyAttribute(lambda o: o.purchase_order.supplier)
    warehouse = factory.LazyAttribute(lambda o: o.purchase_order.destination_warehouse)


class GoodsReceiptLineFactory(DjangoModelFactory):
    class Meta:
        model = GoodsReceiptLine

    tenant = factory.LazyAttribute(lambda o: o.goods_receipt.tenant)
    goods_receipt = factory.SubFactory(GoodsReceiptFactory)
    purchase_order_line = factory.LazyAttribute(lambda o: o.goods_receipt.purchase_order.lines.first())
    quantity = 5
    status = ReceiptLineStatus.DRAFT
    position = factory.Sequence(lambda n: n + 1)


class SequenceFactory(DjangoModelFactory):
    class Meta:
        model = Sequence

    tenant = factory.SubFactory(TenantFactory)
    scope = SequenceScope.PURCHASE_ORDER
    name = factory.Sequence(lambda n: f"sequence-{n}")
    prefix = "PO"
    padding = 6
    step = 1
    next_value = 1
    reset_policy = SequenceResetPolicy.NEVER
    is_active = True


class SupplierOrderReferenceFactory(DjangoModelFactory):
    class Meta:
        model = SupplierOrderReference

    tenant = factory.LazyAttribute(lambda o: o.purchase_order.tenant)
    purchase_order = factory.SubFactory(PurchaseOrderFactory)
    supplier = factory.LazyAttribute(lambda o: o.purchase_order.supplier)
    reference = factory.Sequence(lambda n: f"SUP-REF-{n:06d}")
    status = SupplierOrderReferenceStatus.ACTIVE