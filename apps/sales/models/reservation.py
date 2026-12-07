# apps/sales/models/reservation.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_REFERENCE_MAX_LENGTH,
    ReservationStatus,
)
from apps.sales.managers.reservation import ReservationManager


class Reservation(TenantScopedModel):
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.CASCADE, related_name="reservations", db_index=True)
    line = models.ForeignKey("sales.SalesOrderLine", on_delete=models.CASCADE, related_name="reservations", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    product_variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    stock_reservation = models.ForeignKey("inventory.StockReservation", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    reference = models.CharField(max_length=SALES_REFERENCE_MAX_LENGTH, blank=True, default="", db_index=True)
    status = models.CharField(max_length=32, choices=ReservationStatus.choices, default=ReservationStatus.ACTIVE, db_index=True)
    quantity_reserved = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_consumed = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_released = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    released_at = models.DateTimeField(null=True, blank=True)
    consumed_at = models.DateTimeField(null=True, blank=True)
    release_reason = models.CharField(max_length=500, blank=True, default="")
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = ReservationManager()

    class Meta:
        db_table = "sales_reservation"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity_reserved__gte=0), name="sales_reservation_qty_non_negative"),
            models.CheckConstraint(condition=models.Q(quantity_consumed__gte=0), name="sales_reservation_consumed_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "line"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "expires_at"]),
        ]

    def __str__(self):
        return f"{self.order_id}:{self.line_id}:{self.status}"