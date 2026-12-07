# apps/sales/models/fulfilment.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_REFERENCE_MAX_LENGTH,
    FulfilmentStatus,
)
from apps.sales.managers.fulfilment import FulfilmentManager


class Fulfilment(TenantScopedModel):
    fulfilment_number = models.CharField(max_length=SALES_REFERENCE_MAX_LENGTH, db_index=True)
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.PROTECT, related_name="fulfilments", db_index=True)
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    dispatch = models.ForeignKey("sales.Dispatch", null=True, blank=True, on_delete=models.SET_NULL, related_name="fulfilments")
    status = models.CharField(max_length=32, choices=FulfilmentStatus.choices, default=FulfilmentStatus.PENDING, db_index=True)
    quantity_required = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_fulfilled = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    picked_at = models.DateTimeField(null=True, blank=True)
    packed_at = models.DateTimeField(null=True, blank=True)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    assigned_to = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = FulfilmentManager()

    class Meta:
        db_table = "sales_fulfilment"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "fulfilment_number"], condition=models.Q(is_deleted=False), name="uniq_sales_fulfilment_number_tenant"),
            models.CheckConstraint(condition=models.Q(quantity_required__gte=0), name="sales_fulfilment_qty_required_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "warehouse"]),
        ]

    def __str__(self):
        return f"{self.fulfilment_number}:{self.status}"