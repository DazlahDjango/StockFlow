from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import PurchaseRequestStatus
from apps.procurement.managers.purchase_request import PurchaseRequestManager
from apps.procurement.validators import validate_currency_code, validate_order_note, validate_purchase_request_number


class PurchaseRequest(TenantScopedModel):
    reference = models.CharField(max_length=64, unique=False, db_index=True, validators=[validate_purchase_request_number])
    title = models.CharField(max_length=255, db_index=True)
    status = models.CharField(max_length=32, choices=PurchaseRequestStatus.choices, default=PurchaseRequestStatus.DRAFT, db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    preferred_supplier = models.ForeignKey("suppliers.Supplier", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    currency = models.CharField(max_length=8, blank=True, default="", validators=[validate_currency_code])
    notes = models.TextField(blank=True, default="", validators=[validate_order_note])
    external_reference = models.CharField(max_length=128, blank=True, default="", db_index=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    converted_order = models.ForeignKey("procurement.PurchaseOrder", null=True, blank=True, on_delete=models.SET_NULL, related_name="converted_from_request")
    metadata = models.JSONField(null=True, blank=True)

    objects = PurchaseRequestManager()

    class Meta:
        db_table = "procurement_purchase_request"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "reference"], condition=models.Q(is_deleted=False), name="uniq_procurement_request_reference_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "requested_by"]),
            models.Index(fields=["tenant", "warehouse"]),
            models.Index(fields=["tenant", "preferred_supplier"]),
            models.Index(fields=["tenant", "created_at"]),
        ]

    def __str__(self):
        return self.reference

    def mark_submitted(self, *, by=None, at=None):
        self.status = PurchaseRequestStatus.SUBMITTED
        self.submitted_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "submitted_at", "updated_by", "updated_at"])

    def mark_approved(self, *, by=None, at=None):
        self.status = PurchaseRequestStatus.APPROVED
        self.decided_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "decided_at", "updated_by", "updated_at"])

    def mark_rejected(self, *, by=None, at=None):
        self.status = PurchaseRequestStatus.REJECTED
        self.decided_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "decided_at", "updated_by", "updated_at"])

    def mark_cancelled(self, *, by=None, at=None):
        self.status = PurchaseRequestStatus.CANCELLED
        self.cancelled_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "cancelled_at", "updated_by", "updated_at"])

    def mark_converted(self, *, order, by=None, at=None):
        self.status = PurchaseRequestStatus.CONVERTED
        self.converted_order = order
        self.converted_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "converted_order", "converted_at", "updated_by", "updated_at"])

    def mark_closed(self, *, by=None, at=None):
        self.status = PurchaseRequestStatus.CLOSED
        self.closed_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "closed_at", "updated_by", "updated_at"])