# apps/sales/models/sales_order_line.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_SKU_MAX_LENGTH,
    DiscountType,
    SalesOrderLineStatus,
)
from apps.sales.managers.sales_order_line import SalesOrderLineManager


class SalesOrderLine(TenantScopedModel):
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.CASCADE, related_name="lines", db_index=True)
    position = models.PositiveIntegerField(default=0)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="sales_order_lines", db_index=True)
    product_variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    stock_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    sku = models.CharField(max_length=SALES_SKU_MAX_LENGTH, db_index=True)
    product_name = models.CharField(max_length=255, blank=True, default="")
    unit_of_measure = models.ForeignKey("catalog.UnitOfMeasure", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    status = models.CharField(max_length=32, choices=SalesOrderLineStatus.choices, default=SalesOrderLineStatus.PENDING, db_index=True)
    quantity_ordered = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_reserved = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_fulfilled = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_dispatched = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_returned = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_backordered = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    unit_price = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    discount_type = models.CharField(max_length=16, choices=DiscountType.choices, default=DiscountType.NONE)
    discount_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=8, decimal_places=4, default=0)
    tax_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    subtotal = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    unit_cost = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = SalesOrderLineManager()

    class Meta:
        db_table = "sales_order_line"
        ordering = ["order", "position", "created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity_ordered__gte=0), name="sales_order_line_qty_ordered_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_fulfilled__gte=0), name="sales_order_line_qty_fulfilled_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_dispatched__gte=0), name="sales_order_line_qty_dispatched_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_returned__gte=0), name="sales_order_line_qty_returned_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "product"]),
            models.Index(fields=["tenant", "sku"]),
            models.Index(fields=["tenant", "status"]),
        ]

    def __str__(self):
        return f"{self.order_id}:{self.sku}:{self.quantity_ordered}"