# apps/reporting/models/aggregate.py
from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import (
    AGGREGATE_PERIOD_CHOICES,
    AGGREGATE_PERIOD_DAY,
    AggregateKind,
)
from apps.reporting.managers.aggregate import (
    MovementAggregateTenantManager,
    ProcurementAggregateTenantManager,
    SalesAggregateTenantManager,
    StockAggregateTenantManager,
    SupplierAggregateTenantManager,
    WarehouseAggregateTenantManager,
)
from apps.reporting.validators import (
    validate_aggregate_period,
    validate_snapshot_date,
    validate_snapshot_quantity,
    validate_snapshot_value,
)


class StockAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+", db_index=True)
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.STOCK, db_index=True)
    opening_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    closing_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    average_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    min_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    max_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    inventory_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = StockAggregateTenantManager()

    class Meta:
        verbose_name = "Stock Aggregate"
        verbose_name_plural = "Stock Aggregates"
        ordering = ["-period_start", "warehouse_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "warehouse", "period_start"]),
            models.Index(fields=["tenant", "product", "period_start"]),
            models.Index(fields=["tenant", "category", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "product", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_stock_aggregate_per_tenant_warehouse_product_period",
            ),
            models.CheckConstraint(condition=models.Q(opening_quantity__gte=0), name="stock_aggregate_opening_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(closing_quantity__gte=0), name="stock_aggregate_closing_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.warehouse_id}:{self.product_id}"


class MovementAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+", db_index=True)
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    reason = models.ForeignKey("inventory.StockMovementReason", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.MOVEMENT, db_index=True)
    stock_in = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    stock_out = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    net_change = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    movement_count = models.PositiveIntegerField(default=0)
    inventory_value_delta = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = MovementAggregateTenantManager()

    class Meta:
        verbose_name = "Movement Aggregate"
        verbose_name_plural = "Movement Aggregates"
        ordering = ["-period_start", "warehouse_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "warehouse", "period_start"]),
            models.Index(fields=["tenant", "product", "period_start"]),
            models.Index(fields=["tenant", "category", "period_start"]),
            models.Index(fields=["tenant", "reason", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "product", "reason", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_movement_aggregate_per_tenant_warehouse_product_reason_period",
            ),
            models.CheckConstraint(condition=models.Q(stock_in__gte=0), name="movement_aggregate_stock_in_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_out__gte=0), name="movement_aggregate_stock_out_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.warehouse_id}:{self.product_id}"


class SalesAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.SALES, db_index=True)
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
    metadata = models.JSONField(null=True, blank=True)

    objects = SalesAggregateTenantManager()

    class Meta:
        verbose_name = "Sales Aggregate"
        verbose_name_plural = "Sales Aggregates"
        ordering = ["-period_start", "warehouse_id", "customer_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "warehouse", "period_start"]),
            models.Index(fields=["tenant", "customer", "period_start"]),
            models.Index(fields=["tenant", "product", "period_start"]),
            models.Index(fields=["tenant", "status", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "customer", "product", "status", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_sales_aggregate_per_tenant_warehouse_customer_product_status_period",
            ),
            models.CheckConstraint(condition=models.Q(quantity_ordered__gte=0), name="sales_aggregate_quantity_ordered_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_reserved__gte=0), name="sales_aggregate_quantity_reserved_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_fulfilled__gte=0), name="sales_aggregate_quantity_fulfilled_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_dispatched__gte=0), name="sales_aggregate_quantity_dispatched_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_returned__gte=0), name="sales_aggregate_quantity_returned_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.warehouse_id}:{self.customer_id}:{self.product_id}"


class ProcurementAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    supplier = models.ForeignKey("suppliers.Supplier", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.PROCUREMENT, db_index=True)
    status = models.CharField(max_length=32, blank=True, default="", db_index=True)
    order_count = models.PositiveIntegerField(default=0)
    line_count = models.PositiveIntegerField(default=0)
    quantity_ordered = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_received = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    quantity_outstanding = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_value = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    currency = models.CharField(max_length=3, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = ProcurementAggregateTenantManager()

    class Meta:
        verbose_name = "Procurement Aggregate"
        verbose_name_plural = "Procurement Aggregates"
        ordering = ["-period_start", "warehouse_id", "supplier_id", "product_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "warehouse", "period_start"]),
            models.Index(fields=["tenant", "supplier", "period_start"]),
            models.Index(fields=["tenant", "product", "period_start"]),
            models.Index(fields=["tenant", "status", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "supplier", "product", "status", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_procurement_aggregate_per_tenant_warehouse_supplier_product_status_period",
            ),
            models.CheckConstraint(condition=models.Q(quantity_ordered__gte=0), name="procurement_aggregate_quantity_ordered_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_received__gte=0), name="procurement_aggregate_quantity_received_gte_0"),
            models.CheckConstraint(condition=models.Q(quantity_outstanding__gte=0), name="procurement_aggregate_quantity_outstanding_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.warehouse_id}:{self.supplier_id}:{self.product_id}"


class SupplierAggregate(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.SUPPLIER, db_index=True)
    order_count = models.PositiveIntegerField(default=0)
    total_ordered_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_received_quantity = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_snapshot_quantity])
    total_spend = models.DecimalField(max_digits=18, decimal_places=4, null=True, blank=True, validators=[validate_snapshot_value])
    average_lead_time_days = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    on_time_receipt_count = models.PositiveIntegerField(default=0)
    late_receipt_count = models.PositiveIntegerField(default=0)
    expiring_document_count = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=3, blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = SupplierAggregateTenantManager()

    class Meta:
        verbose_name = "Supplier Aggregate"
        verbose_name_plural = "Supplier Aggregates"
        ordering = ["-period_start", "supplier_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "supplier", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "supplier", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_supplier_aggregate_per_tenant_supplier_period",
            ),
            models.CheckConstraint(condition=models.Q(total_ordered_quantity__gte=0), name="supplier_aggregate_total_ordered_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(total_received_quantity__gte=0), name="supplier_aggregate_total_received_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.supplier_id}"


class WarehouseAggregate(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+", db_index=True)
    period_type = models.CharField(max_length=16, choices=AGGREGATE_PERIOD_CHOICES, default=AGGREGATE_PERIOD_DAY, db_index=True, validators=[validate_aggregate_period])
    period_start = models.DateField(db_index=True, validators=[validate_snapshot_date])
    period_end = models.DateField(db_index=True, validators=[validate_snapshot_date])
    kind = models.CharField(max_length=16, choices=AggregateKind.choices, default=AggregateKind.WAREHOUSE, db_index=True)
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
    metadata = models.JSONField(null=True, blank=True)

    objects = WarehouseAggregateTenantManager()

    class Meta:
        verbose_name = "Warehouse Aggregate"
        verbose_name_plural = "Warehouse Aggregates"
        ordering = ["-period_start", "warehouse_id", "id"]
        indexes = [
            models.Index(fields=["tenant", "period_start"]),
            models.Index(fields=["tenant", "warehouse", "period_start"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "warehouse", "period_type", "period_start"],
                condition=models.Q(is_deleted=False),
                name="uniq_warehouse_aggregate_per_tenant_warehouse_period",
            ),
            models.CheckConstraint(condition=models.Q(stock_in_quantity__gte=0), name="warehouse_aggregate_stock_in_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(stock_out_quantity__gte=0), name="warehouse_aggregate_stock_out_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(closing_quantity__gte=0), name="warehouse_aggregate_closing_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(reserved_quantity__gte=0), name="warehouse_aggregate_reserved_quantity_gte_0"),
            models.CheckConstraint(condition=models.Q(available_quantity__gte=0), name="warehouse_aggregate_available_quantity_gte_0"),
        ]

    def __str__(self):
        return f"{self.period_start}:{self.warehouse_id}"