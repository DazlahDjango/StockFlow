# apps/reporting/models/snapshot.py
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import (
    SnapshotKind,
    SNAPSHOT_GRANULARITY_CHOICES,
    SNAPSHOT_GRANULARITY_DAILY,
)
from apps.reporting.managers.snapshot import (
    DailyStockSnapshotTenantManager,
    DailyMovementAggregateTenantManager,
    DailySalesAggregateTenantManager,
    DailyProcurementAggregateTenantManager,
    DailySupplierAggregateTenantManager,
    DailyWarehouseAggregateTenantManager,
)
from apps.reporting.validators import (
    validate_snapshot_date,
    validate_snapshot_quantity,
    validate_snapshot_value,
    validate_snapshot_granularity,
)


class DailyStockSnapshot(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+", db_index=True)
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.STOCK, db_index=True)
    opening_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    stock_in_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    stock_out_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    closing_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    reserved_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    available_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    unit_cost = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    inventory_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    source_movement_count = models.PositiveIntegerField(default=0)
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailyStockSnapshotTenantManager()
    all_objects = DailyStockSnapshotTenantManager()

    class Meta:
        verbose_name = "Daily Stock Snapshot"
        verbose_name_plural = "Daily Stock Snapshots"
        ordering = ["-snapshot_date", "warehouse_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "snapshot_date"]),
            models.Index(fields=["tenant", "product", "snapshot_date"]),
            models.Index(fields=["tenant", "category", "snapshot_date"]),
            models.Index(fields=["tenant", "granularity", "snapshot_date"]),
            models.Index(fields=["tenant", "kind", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "product", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "product", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_stock_snapshot_per_tenant_warehouse_product_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(opening_quantity__gte=0), name="daily_stock_snapshot_opening_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_in_quantity__gte=0), name="daily_stock_snapshot_stock_in_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_out_quantity__gte=0), name="daily_stock_snapshot_stock_out_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(closing_quantity__gte=0), name="daily_stock_snapshot_closing_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(reserved_quantity__gte=0), name="daily_stock_snapshot_reserved_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(available_quantity__gte=0), name="daily_stock_snapshot_available_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.warehouse_id}:{self.product_id}"


class DailyMovementAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+", db_index=True)
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    reason = models.ForeignKey("inventory.StockMovementReason", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.MOVEMENT, db_index=True)
    stock_in = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    stock_out = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    net_change = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    movement_count = models.PositiveIntegerField(default=0)
    inventory_value_delta = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailyMovementAggregateTenantManager()

    class Meta:
        verbose_name = "Daily Movement Aggregate"
        verbose_name_plural = "Daily Movement Aggregates"
        ordering = ["-snapshot_date", "warehouse_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "snapshot_date"]),
            models.Index(fields=["tenant", "product", "snapshot_date"]),
            models.Index(fields=["tenant", "category", "snapshot_date"]),
            models.Index(fields=["tenant", "reason", "snapshot_date"]),
            models.Index(fields=["tenant", "granularity", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "product", "reason", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_movement_aggregate_per_tenant_warehouse_product_reason_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(stock_in__gte=0), name="daily_movement_aggregate_stock_in_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_out__gte=0), name="daily_movement_aggregate_stock_out_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.warehouse_id}:{self.product_id}:{self.reason_id}"


class DailySalesAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.SALES, db_index=True)
    status = models.CharField(max_length=32, blank=True, default="", db_index=True)
    order_count = models.PositiveIntegerField(default=0)
    line_count = models.PositiveIntegerField(default=0)
    quantity_ordered = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_reserved = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_fulfilled = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_dispatched = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_returned = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    gross_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailySalesAggregateTenantManager()

    class Meta:
        verbose_name = "Daily Sales Aggregate"
        verbose_name_plural = "Daily Sales Aggregates"
        ordering = ["-snapshot_date", "warehouse_id", "customer_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "snapshot_date"]),
            models.Index(fields=["tenant", "customer", "snapshot_date"]),
            models.Index(fields=["tenant", "product", "snapshot_date"]),
            models.Index(fields=["tenant", "status", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "customer", "product", "status", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_sales_aggregate_per_tenant_warehouse_customer_product_status_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(quantity_ordered__gte=0), name="daily_sales_aggregate_quantity_ordered_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_reserved__gte=0), name="daily_sales_aggregate_quantity_reserved_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_fulfilled__gte=0), name="daily_sales_aggregate_quantity_fulfilled_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_dispatched__gte=0), name="daily_sales_aggregate_quantity_dispatched_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_returned__gte=0), name="daily_sales_aggregate_quantity_returned_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.warehouse_id}:{self.customer_id}:{self.product_id}"


class DailyProcurementAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    supplier = models.ForeignKey("suppliers.Supplier", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.PROCUREMENT, db_index=True)
    status = models.CharField(max_length=32, blank=True, default="", db_index=True)
    order_count = models.PositiveIntegerField(default=0)
    line_count = models.PositiveIntegerField(default=0)
    quantity_ordered = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_received = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_outstanding = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailyProcurementAggregateTenantManager()

    class Meta:
        verbose_name = "Daily Procurement Aggregate"
        verbose_name_plural = "Daily Procurement Aggregates"
        ordering = ["-snapshot_date", "warehouse_id", "supplier_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "snapshot_date"]),
            models.Index(fields=["tenant", "supplier", "snapshot_date"]),
            models.Index(fields=["tenant", "product", "snapshot_date"]),
            models.Index(fields=["tenant", "status", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "supplier", "product", "status", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_procurement_aggregate_per_tenant_warehouse_supplier_product_status_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(quantity_ordered__gte=0), name="daily_procurement_aggregate_quantity_ordered_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_received__gte=0), name="daily_procurement_aggregate_quantity_received_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_outstanding__gte=0), name="daily_procurement_aggregate_quantity_outstanding_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.warehouse_id}:{self.supplier_id}:{self.product_id}"


class DailySupplierAggregate(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.SUPPLIER, db_index=True)
    order_count = models.PositiveIntegerField(default=0)
    total_ordered_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_received_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_spend = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    average_lead_time_days = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    on_time_receipt_count = models.PositiveIntegerField(default=0)
    late_receipt_count = models.PositiveIntegerField(default=0)
    expiring_document_count = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=3, blank=True, default="")
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailySupplierAggregateTenantManager()

    class Meta:
        verbose_name = "Daily Supplier Aggregate"
        verbose_name_plural = "Daily Supplier Aggregates"
        ordering = ["-snapshot_date", "supplier_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "supplier", "snapshot_date"]),
            models.Index(fields=["tenant", "granularity", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "supplier", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_supplier_aggregate_per_tenant_supplier_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(total_ordered_quantity__gte=0), name="daily_supplier_aggregate_total_ordered_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(total_received_quantity__gte=0), name="daily_supplier_aggregate_total_received_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.supplier_id}"


class DailyWarehouseAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    snapshot_date = models.DateField(db_index=True, validators=[validate_snapshot_date])
    granularity = models.CharField(max_length=16, choices=SNAPSHOT_GRANULARITY_CHOICES, default=SNAPSHOT_GRANULARITY_DAILY, db_index=True)
    kind = models.CharField(max_length=16, choices=SnapshotKind.choices, default=SnapshotKind.WAREHOUSE, db_index=True)
    stock_in_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    stock_out_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    closing_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    reserved_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    available_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    inventory_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    used_capacity = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    total_capacity = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    capacity_utilization_percent = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    movement_count = models.PositiveIntegerField(default=0)
    is_reconciled = models.BooleanField(default=False, db_index=True)
    reconciled_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = DailyWarehouseAggregateTenantManager()

    class Meta:
        verbose_name = "Daily Warehouse Aggregate"
        verbose_name_plural = "Daily Warehouse Aggregates"
        ordering = ["-snapshot_date", "warehouse_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "snapshot_date"]),
            models.Index(fields=["tenant", "warehouse", "snapshot_date"]),
            models.Index(fields=["tenant", "granularity", "snapshot_date"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "snapshot_date", "granularity"],
                condition=models.Q(is_deleted=False),
                name="uniq_daily_warehouse_aggregate_per_tenant_warehouse_date_granularity",
            ),
            models.CheckConstraint(condition=models.Q(stock_in_quantity__gte=0), name="daily_warehouse_aggregate_stock_in_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_out_quantity__gte=0), name="daily_warehouse_aggregate_stock_out_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(closing_quantity__gte=0), name="daily_warehouse_aggregate_closing_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(reserved_quantity__gte=0), name="daily_warehouse_aggregate_reserved_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(available_quantity__gte=0), name="daily_warehouse_aggregate_available_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.snapshot_date}:{self.warehouse_id}"