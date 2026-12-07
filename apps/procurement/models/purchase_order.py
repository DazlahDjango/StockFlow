from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import PurchaseOrderPriority, PurchaseOrderStatus
from apps.procurement.managers.purchase_order import PurchaseOrderManager
from apps.procurement.validators import validate_currency_code, validate_order_note, validate_purchase_order_number, validate_supplier_reference, validate_tracking_number


class PurchaseOrder(TenantScopedModel):
    reference = models.CharField(max_length=64, unique=False, db_index=True, validators=[validate_purchase_order_number])
    status = models.CharField(max_length=32, choices=PurchaseOrderStatus.choices, default=PurchaseOrderStatus.DRAFT, db_index=True)
    priority = models.CharField(max_length=16, choices=PurchaseOrderPriority.choices, default=PurchaseOrderPriority.NORMAL, db_index=True)
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="+")
    supplier_reference = models.CharField(max_length=128, blank=True, default="", validators=[validate_supplier_reference])
    destination_warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    source_request = models.ForeignKey("procurement.PurchaseRequest", null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    currency = models.CharField(max_length=8, blank=True, default="", validators=[validate_currency_code])
    expected_delivery_date = models.DateField(null=True, blank=True, db_index=True)
    tracking_number = models.CharField(max_length=128, blank=True, default="", validators=[validate_tracking_number])
    notes = models.TextField(blank=True, default="", validators=[validate_order_note])
    external_reference = models.CharField(max_length=128, blank=True, default="", db_index=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = PurchaseOrderManager()

    class Meta:
        db_table = "procurement_purchase_order"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "reference"], condition=models.Q(is_deleted=False), name="uniq_procurement_order_reference_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "supplier"]),
            models.Index(fields=["tenant", "destination_warehouse"]),
            models.Index(fields=["tenant", "expected_delivery_date"]),
            models.Index(fields=["tenant", "priority", "status"]),
            models.Index(fields=["tenant", "source_request"]),
        ]

    def __str__(self):
        return self.reference

    def mark_submitted(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.SUBMITTED
        self.submitted_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "submitted_at", "updated_by", "updated_at"])

    def mark_pending_approval(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.PENDING_APPROVAL
        self.submitted_at = self.submitted_at or at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "submitted_at", "updated_by", "updated_at"])

    def mark_approved(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.APPROVED
        self.approved_by = by
        self.approved_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "approved_by", "approved_at", "updated_by", "updated_at"])

    def mark_rejected(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.REJECTED
        self.rejected_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "rejected_at", "updated_by", "updated_at"])

    def mark_partially_received(self, *, by=None):
        self.status = PurchaseOrderStatus.PARTIALLY_RECEIVED
        self.updated_by = by
        self.save(update_fields=["status", "updated_by", "updated_at"])

    def mark_fully_received(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.FULLY_RECEIVED
        self.updated_by = by
        self.save(update_fields=["status", "updated_by", "updated_at"])

    def mark_cancelled(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.CANCELLED
        self.cancelled_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "cancelled_at", "updated_by", "updated_at"])

    def mark_closed(self, *, by=None, at=None):
        self.status = PurchaseOrderStatus.CLOSED
        self.closed_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "closed_at", "updated_by", "updated_at"])