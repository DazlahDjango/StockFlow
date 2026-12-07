from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.procurement.constants import SupplierOrderReferenceStatus
from apps.procurement.managers.supplier_order_reference import SupplierOrderReferenceManager
from apps.procurement.validators import validate_reference


class SupplierOrderReference(TenantScopedModel):
    purchase_order = models.ForeignKey("procurement.PurchaseOrder", on_delete=models.CASCADE, related_name="supplier_references")
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="+")
    reference = models.CharField(max_length=128, db_index=True, validators=[validate_reference])
    status = models.CharField(max_length=16, choices=SupplierOrderReferenceStatus.choices, default=SupplierOrderReferenceStatus.ACTIVE, db_index=True)
    notes = models.TextField(blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = SupplierOrderReferenceManager()

    class Meta:
        db_table = "procurement_supplier_order_reference"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "supplier", "reference"], condition=models.Q(is_deleted=False), name="uniq_procurement_supplier_reference_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "purchase_order"]),
            models.Index(fields=["tenant", "supplier"]),
            models.Index(fields=["tenant", "status"]),
        ]

    def __str__(self):
        return f"{self.supplier_id}:{self.reference}"