# apps/sales/models/cancellation.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_REASON_MAX_LENGTH,
    SALES_REFERENCE_MAX_LENGTH,
    CancellationReason,
    CancellationStatus,
)
from apps.sales.managers.cancellation import CancellationManager


class Cancellation(TenantScopedModel):
    reference = models.CharField(max_length=SALES_REFERENCE_MAX_LENGTH, blank=True, default="", db_index=True)
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.PROTECT, related_name="cancellations", db_index=True)
    status = models.CharField(max_length=16, choices=CancellationStatus.choices, default=CancellationStatus.REQUESTED, db_index=True)
    reason = models.CharField(max_length=32, choices=CancellationReason.choices, default=CancellationReason.CUSTOMER_REQUEST, db_index=True)
    reason_details = models.TextField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    requested_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    requested_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    rejected_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.CharField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    completed_at = models.DateTimeField(null=True, blank=True)
    release_reservations = models.BooleanField(default=True)
    restock_dispatched = models.BooleanField(default=False)
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = CancellationManager()

    class Meta:
        db_table = "sales_cancellation"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "reason"]),
        ]

    def __str__(self):
        return f"{self.order_id}:{self.status}:{self.reason}"