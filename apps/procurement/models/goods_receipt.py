from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import GoodsReceiptStatus
from apps.procurement.managers.goods_receipt import GoodsReceiptManager
from apps.procurement.validators import validate_goods_receipt_number, validate_receipt_note, validate_supplier_reference, validate_tracking_number


class GoodsReceipt(TenantScopedModel):
    reference = models.CharField(max_length=64, db_index=True, validators=[validate_goods_receipt_number])
    status = models.CharField(max_length=32, choices=GoodsReceiptStatus.choices, default=GoodsReceiptStatus.DRAFT, db_index=True)
    purchase_order = models.ForeignKey("procurement.PurchaseOrder", on_delete=models.PROTECT, related_name="receipts")
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="+")
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="+")
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    posted_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    supplier_reference = models.CharField(max_length=128, blank=True, default="", validators=[validate_supplier_reference])
    tracking_number = models.CharField(max_length=128, blank=True, default="", validators=[validate_tracking_number])
    notes = models.TextField(blank=True, default="", validators=[validate_receipt_note])
    external_reference = models.CharField(max_length=128, blank=True, default="", db_index=True)
    received_at = models.DateTimeField(null=True, blank=True)
    posted_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    reversed_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = GoodsReceiptManager()

    class Meta:
        db_table = "procurement_goods_receipt"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "reference"], condition=models.Q(is_deleted=False), name="uniq_procurement_receipt_reference_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "purchase_order"]),
            models.Index(fields=["tenant", "supplier"]),
            models.Index(fields=["tenant", "warehouse"]),
            models.Index(fields=["tenant", "received_at"]),
        ]

    def __str__(self):
        return self.reference

    def mark_received(self, *, by=None, at=None):
        self.status = GoodsReceiptStatus.DRAFT
        self.received_by = by
        self.received_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "received_by", "received_at", "updated_by", "updated_at"])

    def mark_posted(self, *, by=None, at=None, partial=False):
        self.status = GoodsReceiptStatus.PARTIALLY_POSTED if partial else GoodsReceiptStatus.POSTED
        self.posted_by = by
        self.posted_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "posted_by", "posted_at", "updated_by", "updated_at"])

    def mark_cancelled(self, *, by=None, at=None):
        self.status = GoodsReceiptStatus.CANCELLED
        self.cancelled_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "cancelled_at", "updated_by", "updated_at"])

    def mark_reversed(self, *, by=None, at=None):
        self.status = GoodsReceiptStatus.REVERSED
        self.reversed_at = at or timezone.now()
        self.updated_by = by
        self.save(update_fields=["status", "reversed_at", "updated_by", "updated_at"])