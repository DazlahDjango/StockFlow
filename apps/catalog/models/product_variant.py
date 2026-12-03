# apps/catalog/models/product_variant.py

from django.db import models

from apps.catalog.constants import (
    CATALOG_BARCODE_MAX_LENGTH,
    CATALOG_DEFAULT_VARIANT_STATUS,
    CATALOG_NAME_MAX_LENGTH,
    CATALOG_SKU_MAX_LENGTH,
)
from apps.catalog.managers.product_variant import ProductVariantManager
from apps.catalog.validators import validate_catalog_barcode, validate_catalog_name, validate_catalog_sku, validate_non_negative_decimal
from apps.common.models.tenant_scoped import TenantScopedModel


class ProductVariant(TenantScopedModel):
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="variants", db_index=True)
    name = models.CharField(max_length=CATALOG_NAME_MAX_LENGTH, validators=[validate_catalog_name])
    sku = models.CharField(max_length=CATALOG_SKU_MAX_LENGTH, validators=[validate_catalog_sku], db_index=True)
    barcode = models.CharField(max_length=CATALOG_BARCODE_MAX_LENGTH, blank=True, default="", validators=[validate_catalog_barcode], db_index=True)
    status = models.CharField(max_length=20, choices=CATALOG_DEFAULT_VARIANT_STATUS.__class__.choices, default=CATALOG_DEFAULT_VARIANT_STATUS, db_index=True)
    is_default = models.BooleanField(default=False)
    is_stock_tracked = models.BooleanField(default=True, db_index=True)
    cost_price = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    sell_price = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    weight = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    length = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    width = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    height = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    display_order = models.PositiveIntegerField(default=0)
    attributes = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ProductVariantManager()

    class Meta:
        db_table = "catalog_product_variant"
        ordering = ["product_id", "display_order", "name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "sku"], condition=models.Q(is_deleted=False), name="uniq_variant_sku_per_tenant"),
            models.UniqueConstraint(fields=["tenant", "barcode"], condition=models.Q(is_deleted=False) & ~models.Q(barcode=""), name="uniq_variant_barcode_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "product", "is_deleted"]),
            models.Index(fields=["tenant", "status", "is_deleted"]),
            models.Index(fields=["tenant", "is_default", "is_deleted"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.sku}"