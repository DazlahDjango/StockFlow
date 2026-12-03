from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS
from apps.inventory.managers import InventoryManager
from apps.inventory.validators import validate_positive_quantity


class StockTransferLine(TenantScopedModel):
    transfer = models.ForeignKey("inventory.StockTransfer", on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="+")
    quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, validators=[validate_positive_quantity])

    objects = InventoryManager()
    all_objects = InventoryManager()

    class Meta:
        verbose_name = "Stock Transfer Line"
        verbose_name_plural = "Stock Transfer Lines"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "transfer", "product"], name="uniq_transfer_line_tenant_transfer_product"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="transfer_line_quantity_positive"),
        ]
        indexes = [
            models.Index(fields=["tenant", "transfer"]),
            models.Index(fields=["tenant", "product"]),
        ]

    def __str__(self):
        return f"{self.transfer_id}:{self.product_id}:{self.quantity}"