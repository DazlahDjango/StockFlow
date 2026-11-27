from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import CountStatus, MOVEMENT_NOTE_MAX_LENGTH
from apps.inventory.managers import StockCountManager
from apps.inventory.validators import validate_movement_note


class StockCount(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="counts")
    status = models.CharField(max_length=16, choices=CountStatus.choices, default=CountStatus.OPEN, db_index=True)
    note = models.CharField(max_length=MOVEMENT_NOTE_MAX_LENGTH, blank=True, default="", validators=[validate_movement_note])
    opened_at = models.DateTimeField()
    posted_at = models.DateTimeField(null=True, blank=True)

    objects = StockCountManager()
    all_objects = StockCountManager()

    class Meta:
        verbose_name = "Stock Count"
        verbose_name_plural = "Stock Counts"
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "warehouse", "status"]),
        ]

    def __str__(self):
        return f"{self.warehouse_id}:{self.status}"