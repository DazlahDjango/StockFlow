from django.db import models

from apps.common.models import TenantScopedModel
from apps.inventory.constants import MOVEMENT_REFERENCE_MAX_LENGTH, QUANTITY_DECIMAL_PLACES, QUANTITY_MAX_DIGITS, ReferenceType, ReservationStatus
from apps.inventory.managers import StockReservationManager
from apps.inventory.validators import validate_movement_reference, validate_positive_quantity


class StockReservation(TenantScopedModel):
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="stock_reservations")
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="stock_reservations")
    quantity = models.DecimalField(max_digits=QUANTITY_MAX_DIGITS, decimal_places=QUANTITY_DECIMAL_PLACES, validators=[validate_positive_quantity])
    reference_type = models.CharField(max_length=32, choices=ReferenceType.choices, db_index=True)
    reference_id = models.CharField(max_length=MOVEMENT_REFERENCE_MAX_LENGTH, db_index=True, validators=[validate_movement_reference])
    status = models.CharField(max_length=16, choices=ReservationStatus.choices, default=ReservationStatus.ACTIVE, db_index=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    committed_movement = models.ForeignKey("inventory.StockMovement", null=True, blank=True, on_delete=models.PROTECT, related_name="+")

    objects = StockReservationManager()
    all_objects = StockReservationManager()

    class Meta:
        verbose_name = "Stock Reservation"
        verbose_name_plural = "Stock Reservations"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "product", "warehouse", "reference_type", "reference_id"], name="uniq_reservation_tenant_product_warehouse_reference"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="reservation_quantity_positive"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status", "expires_at"]),
            models.Index(fields=["tenant", "product", "warehouse", "status"]),
            models.Index(fields=["tenant", "reference_type", "reference_id"]),
        ]

    def __str__(self):
        return f"{self.product_id}@{self.warehouse_id}:{self.quantity}:{self.status}"