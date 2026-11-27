from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS
from apps.inventory.managers import InventoryManager
from apps.inventory.validators import validate_non_negative_quantity


class StockCountLine(TenantScopedModel):
    count = models.ForeignKey("inventory.StockCount", on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+")
    book_quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0, validators=[validate_non_negative_quantity])
    counted_quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0, validators=[validate_non_negative_quantity])
    variance = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0)
    applied_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    objects = InventoryManager()
    all_objects = InventoryManager()

    class Meta:
        verbose_name = "Stock Count Line"
        verbose_name_plural = "Stock Count Lines"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "count", "product"], name="uniq_count_line_tenant_count_product"),
        ]
        indexes = [
            models.Index(fields=["tenant", "count"]),
            models.Index(fields=["tenant", "product"]),
        ]

    def __str__(self):
        return f"{self.count_id}:{self.product_id}:{self.counted_quantity}"