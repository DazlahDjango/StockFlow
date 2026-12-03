from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS
from apps.inventory.managers import StockBalanceManager
from apps.inventory.validators import validate_non_negative_quantity


class StockBalance(TenantScopedModel):
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="stock_balances")
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="stock_balances")
    quantity_on_hand = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0, validators=[validate_non_negative_quantity])
    quantity_reserved = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, default=0, validators=[validate_non_negative_quantity])
    last_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    objects = StockBalanceManager()
    all_objects = StockBalanceManager()

    class Meta:
        verbose_name = "Stock Balance"
        verbose_name_plural = "Stock Balances"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "product", "warehouse"], name="uniq_balance_tenant_product_warehouse"),
            models.CheckConstraint(condition=models.Q(quantity_on_hand__gte=0), name="balance_on_hand_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_reserved__gte=0), name="balance_reserved_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_reserved__lte=models.F("quantity_on_hand")), name="balance_reserved_lte_on_hand"),
        ]
        indexes = [
            models.Index(fields=["tenant", "warehouse", "product"]),
            models.Index(fields=["tenant", "product"]),
        ]

    def __str__(self):
        return f"{self.product_id}@{self.warehouse_id}:{self.quantity_on_hand}"