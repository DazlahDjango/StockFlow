import factory
from factory.django import DjangoModelFactory
from django.utils import timezone
from apps.catalog.tests.factories import ProductFactory
from apps.inventory.constants import AdjustmentStatus, CountStatus, MovementDirection, MovementType, ReferenceType, ReservationStatus, TransferStatus
from apps.inventory.models import MovementReference, StockAdjustment, StockAdjustmentLine, StockBalance, StockCount, StockCountLine, StockMovement, StockMovementReason, StockReservation, StockTransfer, StockTransferLine
from apps.tenants.tests.factories import TenantFactory
from apps.warehouse.tests.factories import WarehouseFactory

class StockMovementReasonFactory(DjangoModelFactory):
    class Meta:
        model = StockMovementReason

    tenant = factory.SubFactory(TenantFactory)
    code = factory.Sequence(lambda n: f"RSN-{n:04d}")
    label = factory.Faker("word")
    movement_type = MovementType.RECEIPT
    is_system = False
    is_active = True

class StockMovementFactory(DjangoModelFactory):
    class Meta:
        model = StockMovement

    tenant = factory.SubFactory(TenantFactory)
    product = factory.SubFactory(ProductFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    movement_type = MovementType.RECEIPT
    direction = MovementDirection.IN
    quantity = 10
    reference_type = ReferenceType.GOODS_RECEIPT
    reference_id = factory.Sequence(lambda n: f"REF-{n}")
    occurred_at = factory.LazyFunction(timezone.now)
    idempotency_key = factory.Sequence(lambda n: f"inventory-idem-key-{n:010d}")

class StockBalanceFactory(DjangoModelFactory):
    class Meta:
        model = StockBalance

    tenant = factory.SubFactory(TenantFactory)
    product = factory.SubFactory(ProductFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    quantity_on_hand = 0
    quantity_reserved = 0

class StockReservationFactory(DjangoModelFactory):
    class Meta:
        model = StockReservation

    tenant = factory.SubFactory(TenantFactory)
    product = factory.SubFactory(ProductFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    quantity = 5
    reference_type = ReferenceType.SALES_ORDER
    reference_id = factory.Sequence(lambda n: f"SO-{n}")
    status = ReservationStatus.ACTIVE
    expires_at = None

class StockTransferFactory(DjangoModelFactory):
    class Meta:
        model = StockTransfer

    tenant = factory.SubFactory(TenantFactory)
    source_warehouse = factory.SubFactory(WarehouseFactory)
    destination_warehouse = factory.SubFactory(WarehouseFactory)
    status = TransferStatus.DRAFT
    note = ""

class StockTransferLineFactory(DjangoModelFactory):
    class Meta:
        model = StockTransferLine

    tenant = factory.LazyAttribute(lambda o: o.transfer.tenant)
    transfer = factory.SubFactory(StockTransferFactory)
    product = factory.SubFactory(ProductFactory)
    quantity = 5

class StockAdjustmentFactory(DjangoModelFactory):
    class Meta:
        model = StockAdjustment

    tenant = factory.SubFactory(TenantFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    reason = factory.SubFactory(StockMovementReasonFactory)
    status = AdjustmentStatus.DRAFT
    note = ""

class StockAdjustmentLineFactory(DjangoModelFactory):
    class Meta:
        model = StockAdjustmentLine

    tenant = factory.LazyAttribute(lambda o: o.adjustment.tenant)
    adjustment = factory.SubFactory(StockAdjustmentFactory)
    product = factory.SubFactory(ProductFactory)
    quantity = 5
    book_quantity = 10

class StockCountFactory(DjangoModelFactory):
    class Meta:
        model = StockCount

    tenant = factory.SubFactory(TenantFactory)
    warehouse = factory.SubFactory(WarehouseFactory)
    status = CountStatus.OPEN
    opened_at = factory.LazyFunction(timezone.now)

class StockCountLineFactory(DjangoModelFactory):
    class Meta:
        model = StockCountLine

    tenant = factory.LazyAttribute(lambda o: o.count.tenant)
    count = factory.SubFactory(StockCountFactory)
    product = factory.SubFactory(ProductFactory)
    book_quantity = 10
    counted_quantity = 10
    variance = 0

class MovementReferenceFactory(DjangoModelFactory):
    class Meta:
        model = MovementReference

    tenant = factory.SubFactory(TenantFactory)
    idempotency_key = factory.Sequence(lambda n: f"inventory-idem-{n:010d}")
    reference_type = ReferenceType.PURCHASE_ORDER
    reference_id = factory.Sequence(lambda n: f"PO-{n}")