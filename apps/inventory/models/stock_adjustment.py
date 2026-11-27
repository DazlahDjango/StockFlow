from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import MOVEMENT_NOTE_MAX_LENGTH, AdjustmentStatus
from apps.inventory.managers import StockAdjustmentManager
from apps.inventory.validators import validate_movement_note


class StockAdjustment(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="adjustments")
    reason = models.ForeignKey("inventory.StockMovementReason", on_delete=models.PROTECT, related_name="adjustments")
    status = models.CharField(max_length=32, choices=AdjustmentStatus.choices, default=AdjustmentStatus.DRAFT, db_index=True)
    note = models.CharField(max_length=MOVEMENT_NOTE_MAX_LENGTH, blank=True, default="", validators=[validate_movement_note])
    posted_at = models.DateTimeField(null=True, blank=True)

    objects = StockAdjustmentManager()
    all_objects = StockAdjustmentManager()

    class Meta:
        verbose_name = "Stock Adjustment"
        verbose_name_plural = "Stock Adjustments"
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "warehouse", "status"]),
            models.Index(fields=["tenant", "reason"]),
        ]

    def __str__(self):
        return f"{self.warehouse_id}:{self.status}"