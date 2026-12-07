# apps/sales/models/return_order.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_NOTES_MAX_LENGTH,
    SALES_REASON_MAX_LENGTH,
    SALES_RETURN_NUMBER_MAX_LENGTH,
    ReturnReason,
    ReturnStatus,
)
from apps.sales.managers.return_order import ReturnOrderManager


class ReturnOrder(TenantScopedModel):
    return_number = models.CharField(max_length=SALES_RETURN_NUMBER_MAX_LENGTH, db_index=True)
    order = models.ForeignKey("sales.SalesOrder", on_delete=models.PROTECT, related_name="returns", db_index=True)
    dispatch = models.ForeignKey("sales.Dispatch", null=True, blank=True, on_delete=models.SET_NULL, related_name="returns", db_index=True)
    customer = models.ForeignKey("sales.Customer", null=True, blank=True, on_delete=models.PROTECT, related_name="returns", db_index=True)
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="sales_returns", db_index=True)
    status = models.CharField(max_length=32, choices=ReturnStatus.choices, default=ReturnStatus.REQUESTED, db_index=True)
    reason = models.CharField(max_length=32, choices=ReturnReason.choices, default=ReturnReason.OTHER, db_index=True)
    reason_details = models.TextField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    requested_at = models.DateTimeField(null=True, blank=True)
    requested_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    rejected_at = models.DateTimeField(null=True, blank=True)
    rejected_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    rejection_reason = models.CharField(max_length=SALES_REASON_MAX_LENGTH, blank=True, default="")
    received_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    quantity_returned = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_restocked = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    quantity_written_off = models.DecimalField(max_digits=18, decimal_places=3, default=0)
    refund_amount = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    restock_fee = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default="USD")
    notes = models.TextField(max_length=SALES_NOTES_MAX_LENGTH, blank=True, default="")
    internal_notes = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = ReturnOrderManager()

    class Meta:
        db_table = "sales_return_order"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "return_number"], condition=models.Q(is_deleted=False), name="uniq_sales_return_number_tenant"),
            models.CheckConstraint(condition=models.Q(quantity_returned__gte=0), name="sales_return_qty_returned_non_negative"),
            models.CheckConstraint(condition=models.Q(refund_amount__gte=0), name="sales_return_refund_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "return_number"]),
            models.Index(fields=["tenant", "order"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "customer"]),
            models.Index(fields=["tenant", "warehouse"]),
        ]

    def __str__(self):
        return f"{self.return_number}:{self.status}"