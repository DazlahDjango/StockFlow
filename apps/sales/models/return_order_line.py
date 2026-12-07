# apps/sales/models/return_order_line.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_SKU_MAX_LENGTH,
    ReturnDisposition,
)
from apps.sales.managers.return_order_line import ReturnOrderLineManager


class ReturnOrderLine(TenantScopedModel):
    return_order = models.ForeignKey("sales.ReturnOrder", on_delete=models.CASCADE, related_name="lines", db_index=True)
    order_line = models.ForeignKey("sales.SalesOrderLine", null=True, blank=True, on_delete=models.PROTECT, related_name="return_lines", db_index=True)
    position = models.PositiveIntegerField(default=0)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    product_variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    sku = models.CharField(max_length=SALES_SKU_MAX_LENGTH, db_index=True)
    product_name = models.CharField(max_length=255, blank=True, default="")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    disposition = models.CharField(max_length=32, choices=ReturnDisposition.choices, default=ReturnDisposition.PENDING_INSPECTION, db_index=True)
    quantity_returned = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_processed = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    unit_price = models.DecimalField(max_digits=18, decimal_places=4, default=0)
    refund_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    restock_fee = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    restocked_at = models.DateTimeField(null=True, blank=True)
    inspected_at = models.DateTimeField(null=True, blank=True)
    inspected_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    stock_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = ReturnOrderLineManager()

    class Meta:
        db_table = "sales_return_order_line"
        ordering = ["return_order", "position", "created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity_returned__gte=0), name="sales_return_line_qty_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_processed__gte=0), name="sales_return_line_processed_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "return_order"]),
            models.Index(fields=["tenant", "order_line"]),
            models.Index(fields=["tenant", "product"]),
            models.Index(fields=["tenant", "disposition"]),
        ]

    def __str__(self):
        return f"{self.return_order_id}:{self.sku}:{self.quantity_returned}"