# apps/sales/models/dispatch.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_CARRIER_MAX_LENGTH,
    SALES_DISPATCH_NUMBER_MAX_LENGTH,
    SALES_NOTES_MAX_LENGTH,
    SALES_TRACKING_NUMBER_MAX_LENGTH,
    DispatchStatus,
)
from apps.sales.managers.dispatch import DispatchManager


class Dispatch(TenantScopedModel):
    dispatch_number = models.CharField(max_length=SALES_DISPATCH_NUMBER_MAX_LENGTH, db_index=True)
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.PROTECT, related_name="dispatches", db_index=True)
    fulfilment = models.ForeignKey("sales.Fulfilment", null=True, blank=True, on_delete=models.SET_NULL, related_name="dispatch_records")
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.PROTECT, related_name="dispatches", db_index=True)
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+", db_index=True)
    status = models.CharField(max_length=16, choices=DispatchStatus.choices, default=DispatchStatus.DRAFT, db_index=True)
    carrier = models.CharField(max_length=SALES_CARRIER_MAX_LENGTH, blank=True, default="")
    tracking_number = models.CharField(max_length=SALES_TRACKING_NUMBER_MAX_LENGTH, blank=True, default="", db_index=True)
    shipping_method = models.CharField(max_length=32, blank=True, default="")
    quantity_dispatched = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    dispatched_at = models.DateTimeField(null=True, blank=True, db_index=True)
    expected_delivery_at = models.DateTimeField(null=True, blank=True, db_index=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    shipped_from = models.JSONField(default=dict, blank=True)
    shipped_to = models.JSONField(default=dict, blank=True)
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = DispatchManager()

    class Meta:
        db_table = "sales_dispatch"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "dispatch_number"], condition=models.Q(is_deleted=False), name="uniq_sales_dispatch_number_tenant"),
            models.CheckConstraint(condition=models.Q(quantity_dispatched__gte=0), name="sales_dispatch_qty_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "dispatch_number"]),
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "tracking_number"]),
            models.Index(fields=["tenant", "dispatched_at"]),
        ]
    def __str__(self):
        return f"{self.dispatch_number}:{self.status}"