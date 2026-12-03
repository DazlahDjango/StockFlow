from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS
from apps.inventory.managers import InventoryManager
from apps.inventory.validators import validate_non_negative_quantity, validate_positive_quantity


class StockAdjustmentLine(TenantScopedModel):
    adjustment = models.ForeignKey("inventory.StockAdjustment", on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+")
    quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, validators=[validate_positive_quantity])
    book_quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0, validators=[validate_non_negative_quantity])
    applied_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    objects = InventoryManager()
    all_objects = InventoryManager()

    class Meta:
        verbose_name = "Stock Adjustment Line"
        verbose_name_plural = "Stock Adjustment Lines"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "adjustment", "product"], name="uniq_adjustment_line_tenant_adjustment_product"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="adjustment_line_quantity_positive"),
        ]
        indexes = [
            models.Index(fields=["tenant", "adjustment"]),
            models.Index(fields=["tenant", "product"]),
        ]

    def __str__(self):
        return f"{self.adjustment_id}:{self.product_id}:{self.quantity}"