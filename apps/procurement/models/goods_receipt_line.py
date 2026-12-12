from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import ReceiptLineStatus
from apps.procurement.managers.goods_receipt_line import GoodsReceiptLineManager
from apps.procurement.validators import validate_line_note, validate_product_sku, validate_receipt_line_quantity, validate_unit_of_measure


class GoodsReceiptLine(TenantScopedModel):
    goods_receipt = models.ForeignKey("procurement.GoodsReceipt", on_delete=models.CASCADE, related_name="lines")
    purchase_order_line = models.ForeignKey("procurement.PurchaseOrderLine", on_delete=models.PROTECT, related_name="receipt_lines")
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    product_sku = models.CharField(max_length=64, blank=True, default="", db_index=True, validators=[validate_product_sku])
    product_name = models.CharField(max_length=255)
    unit_of_measure = models.CharField(max_length=32, blank=True, default="", validators=[validate_unit_of_measure])
    quantity = models.DecimalField(max_digits=18, decimal_places=4, validators=[validate_receipt_line_quantity])
    status = models.CharField(max_length=16, choices=ReceiptLineStatus.choices, default=ReceiptLineStatus.DRAFT, db_index=True)
    position = models.PositiveIntegerField(default=0, db_index=True)
    notes = models.TextField(blank=True, default="", validators=[validate_line_note])
    metadata = models.JSONField(null=True, blank=True)

    objects = GoodsReceiptLineManager()

    class Meta:
        db_table = "procurement_goods_receipt_line"
        base_manager_name = "objects"
        ordering = ["goods_receipt_id", "position", "created_at"]
        indexes = [
            models.Index(fields=["tenant", "goods_receipt"]),
            models.Index(fields=["tenant", "purchase_order_line"]),
            models.Index(fields=["tenant", "product"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["goods_receipt", "position"], condition=models.Q(is_deleted=False), name="uniq_procurement_receipt_line_position"),
        ]

    def __str__(self):
        return f"{self.goods_receipt_id}:{self.product_name}"