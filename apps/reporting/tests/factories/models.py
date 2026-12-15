# apps/reporting/tests/factories/models.py
import factory
from factory.django import DjangoModelFactory

from apps.reporting.models import (
    ActivityFeedEntry,
    AuditActivityEntry,
    DailyMovementAggregate,
    DailyProcurementAggregate,
    DailySalesAggregate,
    DailyStockSnapshot,
    DailySupplierAggregate,
    DailyWarehouseAggregate,
    MovementAggregate,
    ProcurementAggregate,
    ReportExportJob,
    ReportRun,
    SalesAggregate,
    SavedReportDefinition,
    StockAggregate,
    SupplierAggregate,
    WarehouseAggregate,
)

__all__ = [
    "DailyStockSnapshotFactory",
    "DailyMovementAggregateFactory",
    "DailySalesAggregateFactory",
    "DailyProcurementAggregateFactory",
    "DailySupplierAggregateFactory",
    "DailyWarehouseAggregateFactory",
    "StockAggregateFactory",
    "MovementAggregateFactory",
    "SalesAggregateFactory",
    "ProcurementAggregateFactory",
    "SupplierAggregateFactory",
    "WarehouseAggregateFactory",
    "ActivityFeedEntryFactory",
    "AuditActivityEntryFactory",
    "ReportExportJobFactory",
    "SavedReportDefinitionFactory",
    "ReportRunFactory",
]


class _TenantScopedBase(DjangoModelFactory):
    pass


class DailyStockSnapshotFactory(_TenantScopedBase):
    class Meta:
        model = DailyStockSnapshot

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    product = factory.SubFactory("apps.catalog.tests.factories.ProductFactory")
    category = None
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "stock"
    opening_quantity = 0
    stock_in_quantity = 0
    stock_out_quantity = 0
    closing_quantity = 0
    reserved_quantity = 0
    available_quantity = 0
    unit_cost = None
    inventory_value = None
    currency = ""
    source_movement_count = 0
    is_reconciled = False
    metadata = factory.LazyFunction(dict)


class DailyMovementAggregateFactory(_TenantScopedBase):
    class Meta:
        model = DailyMovementAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    product = factory.SubFactory("apps.catalog.tests.factories.ProductFactory")
    category = None
    reason = None
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "movement"
    stock_in = 0
    stock_out = 0
    net_change = 0
    movement_count = 0
    metadata = factory.LazyFunction(dict)


class DailySalesAggregateFactory(_TenantScopedBase):
    class Meta:
        model = DailySalesAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    customer = None
    product = None
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "sales"
    status = ""
    order_count = 0
    line_count = 0
    quantity_ordered = 0
    quantity_reserved = 0
    quantity_fulfilled = 0
    quantity_dispatched = 0
    quantity_returned = 0
    gross_value = None
    currency = ""
    is_reconciled = False
    metadata = factory.LazyFunction(dict)


class DailyProcurementAggregateFactory(_TenantScopedBase):
    class Meta:
        model = DailyProcurementAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    supplier = None
    product = None
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "procurement"
    status = ""
    order_count = 0
    line_count = 0
    quantity_ordered = 0
    quantity_received = 0
    quantity_outstanding = 0
    total_value = None
    currency = ""
    is_reconciled = False
    metadata = factory.LazyFunction(dict)


class DailySupplierAggregateFactory(_TenantScopedBase):
    class Meta:
        model = DailySupplierAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    supplier = factory.SubFactory("apps.suppliers.tests.factories.SupplierFactory")
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "supplier"
    order_count = 0
    total_ordered_quantity = 0
    total_received_quantity = 0
    total_spend = None
    average_lead_time_days = None
    on_time_receipt_count = 0
    late_receipt_count = 0
    expiring_document_count = 0
    currency = ""
    is_reconciled = False
    metadata = factory.LazyFunction(dict)


class DailyWarehouseAggregateFactory(_TenantScopedBase):
    class Meta:
        model = DailyWarehouseAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    snapshot_date = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    granularity = "daily"
    kind = "warehouse"
    stock_in_quantity = 0
    stock_out_quantity = 0
    closing_quantity = 0
    reserved_quantity = 0
    available_quantity = 0
    inventory_value = None
    used_capacity = None
    total_capacity = None
    capacity_utilization_percent = None
    movement_count = 0
    is_reconciled = False
    metadata = factory.LazyFunction(dict)


class StockAggregateFactory(_TenantScopedBase):
    class Meta:
        model = StockAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    product = factory.SubFactory("apps.catalog.tests.factories.ProductFactory")
    category = None
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "stock"
    opening_quantity = 0
    closing_quantity = 0
    average_quantity = 0
    min_quantity = 0
    max_quantity = 0
    inventory_value = None
    currency = ""
    metadata = factory.LazyFunction(dict)


class MovementAggregateFactory(_TenantScopedBase):
    class Meta:
        model = MovementAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    product = factory.SubFactory("apps.catalog.tests.factories.ProductFactory")
    category = None
    reason = None
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "movement"
    stock_in = 0
    stock_out = 0
    net_change = 0
    movement_count = 0
    metadata = factory.LazyFunction(dict)


class SalesAggregateFactory(_TenantScopedBase):
    class Meta:
        model = SalesAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    customer = None
    product = None
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "sales"
    status = ""
    order_count = 0
    line_count = 0
    quantity_ordered = 0
    quantity_reserved = 0
    quantity_fulfilled = 0
    quantity_dispatched = 0
    quantity_returned = 0
    gross_value = None
    currency = ""
    metadata = factory.LazyFunction(dict)


class ProcurementAggregateFactory(_TenantScopedBase):
    class Meta:
        model = ProcurementAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    supplier = None
    product = None
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "procurement"
    status = ""
    order_count = 0
    line_count = 0
    quantity_ordered = 0
    quantity_received = 0
    quantity_outstanding = 0
    total_value = None
    currency = ""
    metadata = factory.LazyFunction(dict)


class SupplierAggregateFactory(_TenantScopedBase):
    class Meta:
        model = SupplierAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    supplier = factory.SubFactory("apps.suppliers.tests.factories.SupplierFactory")
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "supplier"
    order_count = 0
    total_ordered_quantity = 0
    total_received_quantity = 0
    total_spend = None
    average_lead_time_days = None
    on_time_receipt_count = 0
    late_receipt_count = 0
    expiring_document_count = 0
    currency = ""
    metadata = factory.LazyFunction(dict)


class WarehouseAggregateFactory(_TenantScopedBase):
    class Meta:
        model = WarehouseAggregate

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    warehouse = factory.SubFactory("apps.warehouse.tests.factories.WarehouseFactory")
    period_type = "day"
    period_start = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    period_end = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["localdate"]).localdate())
    kind = "warehouse"
    stock_in_quantity = 0
    stock_out_quantity = 0
    closing_quantity = 0
    reserved_quantity = 0
    available_quantity = 0
    inventory_value = None
    used_capacity = None
    total_capacity = None
    capacity_utilization_percent = None
    movement_count = 0
    metadata = factory.LazyFunction(dict)


class ActivityFeedEntryFactory(_TenantScopedBase):
    class Meta:
        model = ActivityFeedEntry

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    source = "inventory"
    action = "movement_posted"
    target_type = "inventory.movement"
    target_id = factory.Sequence(lambda n: str(n + 1))
    actor = factory.SubFactory("apps.reporting.tests.factories.tenancy.UserFactory")
    actor_label = ""
    warehouse = None
    occurred_at = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["now"]).now())
    summary = ""
    metadata = factory.LazyFunction(dict)
    source_event_id = factory.Sequence(lambda n: f"evt-{n}")
    is_read = False
    read_at = None


class AuditActivityEntryFactory(_TenantScopedBase):
    class Meta:
        model = AuditActivityEntry

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    audit_event_id = factory.Sequence(lambda n: f"audit-{n}")
    source = "accounts"
    action = "user_created"
    target_type = "accounts.user"
    target_id = factory.Sequence(lambda n: str(n + 1))
    actor = factory.SubFactory("apps.reporting.tests.factories.tenancy.UserFactory")
    occurred_at = factory.LazyFunction(lambda: __import__("django.utils.timezone", fromlist=["now"]).now())
    summary = ""
    metadata = factory.LazyFunction(dict)
    is_read = False
    read_at = None


class ReportExportJobFactory(_TenantScopedBase):
    class Meta:
        model = ReportExportJob

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    report_key = "accounts.users.summary"
    report_name = "Users summary"
    format = "csv"
    status = "pending"
    requested_by = factory.SubFactory("apps.reporting.tests.factories.tenancy.UserFactory")
    warehouse = None
    parameters = factory.LazyFunction(dict)
    scope_payload = factory.LazyFunction(dict)
    row_count = 0
    file = None
    file_name = ""
    file_size = None
    content_type = ""
    error_message = ""
    started_at = None
    completed_at = None
    expires_at = None
    retention_days = 7
    task_id = ""
    idempotency_key = factory.Sequence(lambda n: f"idem-{n}")
    metadata = factory.LazyFunction(dict)


class SavedReportDefinitionFactory(_TenantScopedBase):
    class Meta:
        model = SavedReportDefinition

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    owner = factory.SubFactory("apps.reporting.tests.factories.tenancy.UserFactory")
    report_key = "accounts.users.summary"
    name = factory.Sequence(lambda n: f"Saved report {n}")
    description = ""
    category = ""
    visibility = "private"
    shared_with_roles = None
    parameters = factory.LazyFunction(dict)
    filters = factory.LazyFunction(dict)
    is_default = False
    last_run_at = None
    run_count = 0
    metadata = factory.LazyFunction(dict)


class ReportRunFactory(_TenantScopedBase):
    class Meta:
        model = ReportRun

    tenant = factory.SubFactory("apps.reporting.tests.factories.tenancy.TenantFactory")
    report_key = "accounts.users.summary"
    actor = factory.SubFactory("apps.reporting.tests.factories.tenancy.UserFactory")
    warehouse = None
    scope_payload = factory.LazyFunction(dict)
    parameters = factory.LazyFunction(dict)
    duration_ms = 10
    row_count = 1
    succeeded = True
    error_message = ""
    metadata = factory.LazyFunction(dict)