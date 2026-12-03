from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import MOVEMENT_NOTE_MAX_LENGTH, TransferStatus
from apps.inventory.managers import StockTransferManager
from apps.inventory.validators import validate_movement_note


class StockTransfer(TenantScopedModel):
    source_warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="transfers_out")
    destination_warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="transfers_in")
    status = models.CharField(max_length=16, choices=TransferStatus.choices, default=TransferStatus.DRAFT, db_index=True)
    note = models.CharField(max_length=MOVEMENT_NOTE_MAX_LENGTH, blank=True, default="", validators=[validate_movement_note])
    completed_at = models.DateTimeField(null=True, blank=True)

    objects = StockTransferManager()
    all_objects = StockTransferManager()

    class Meta:
        verbose_name = "Stock Transfer"
        verbose_name_plural = "Stock Transfers"
        constraints = [
            models.CheckConstraint(condition=~models.Q(source_warehouse=models.F("destination_warehouse")), name="transfer_warehouses_differ"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "source_warehouse", "status"]),
            models.Index(fields=["tenant", "destination_warehouse", "status"]),
        ]

    def __str__(self):
        return f"{self.source_warehouse_id}->{self.destination_warehouse_id}:{self.status}"