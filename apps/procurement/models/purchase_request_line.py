from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.managers.purchase_request_line import PurchaseRequestLineManager
from apps.procurement.validators import validate_line_note, validate_order_line_quantity, validate_order_line_unit_price, validate_product_sku, validate_unit_of_measure


class PurchaseRequestLine(TenantScopedModel):
    purchase_request = models.ForeignKey("procurement.PurchaseRequest", on_delete=models.CASCADE, related_name="lines")
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    product_sku = models.CharField(max_length=64, blank=True, default="", db_index=True, validators=[validate_product_sku])
    product_name = models.CharField(max_length=255)
    unit_of_measure = models.CharField(max_length=32, blank=True, default="", validators=[validate_unit_of_measure])
    quantity = models.DecimalField(max_digits=18, decimal_places=4, validators=[validate_order_line_quantity])
    estimated_unit_price = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_order_line_unit_price])
    line_total = models.DecimalField(max_digits=20, decimal_places=4, default=0)
    position = models.PositiveIntegerField(default=0, db_index=True)
    notes = models.TextField(blank=True, default="", validators=[validate_line_note])
    metadata = models.JSONField(null=True, blank=True)

    objects = PurchaseRequestLineManager()

    class Meta:
        db_table = "procurement_purchase_request_line"
        base_manager_name = "objects"
        ordering = ["purchase_request_id", "position", "created_at"]
        indexes = [
            models.Index(fields=["tenant", "purchase_request"]),
            models.Index(fields=["tenant", "product"]),
            models.Index(fields=["tenant", "product_sku"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["purchase_request", "position"], condition=models.Q(is_deleted=False), name="uniq_procurement_request_line_position"),
        ]

    def __str__(self):
        return f"{self.purchase_request_id}:{self.product_name}"