# apps/catalog/models/product.py

from django.db import models
from django.utils.text import slugify

from apps.catalog.constants import (
    CATALOG_BARCODE_MAX_LENGTH,
    CATALOG_DEFAULT_LOW_STOCK_THRESHOLD,
    CATALOG_DEFAULT_PRODUCT_TYPE,
    CATALOG_DEFAULT_REORDER_POINT,
    CATALOG_DEFAULT_REORDER_QUANTITY,
    CATALOG_DEFAULT_STATUS,
    CATALOG_DESCRIPTION_MAX_LENGTH,
    CATALOG_NAME_MAX_LENGTH,
    CATALOG_SHORT_DESCRIPTION_MAX_LENGTH,
    CATALOG_SKU_MAX_LENGTH,
    CATALOG_SLUG_MAX_LENGTH,
)
from apps.catalog.managers.product import ProductManager
from apps.catalog.validators import (
    validate_catalog_barcode,
    validate_catalog_name,
    validate_catalog_sku,
    validate_catalog_slug,
    validate_non_negative_decimal,
    validate_positive_quantity,
)
from apps.common.models.tenant_scoped import TenantScopedModel


class Product(TenantScopedModel):
    name = models.CharField(max_length=CATALOG_NAME_MAX_LENGTH, validators=[validate_catalog_name])
    slug = models.CharField(max_length=CATALOG_SLUG_MAX_LENGTH, validators=[validate_catalog_slug], db_index=True)
    sku = models.CharField(max_length=CATALOG_SKU_MAX_LENGTH, validators=[validate_catalog_sku], db_index=True)
    barcode = models.CharField(max_length=CATALOG_BARCODE_MAX_LENGTH, blank=True, default="", validators=[validate_catalog_barcode], db_index=True)
    short_description = models.CharField(max_length=CATALOG_SHORT_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    description = models.TextField(max_length=CATALOG_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.PROTECT, related_name="products", db_index=True)
    unit_of_measure = models.ForeignKey("catalog.UnitOfMeasure", null=True, blank=True, on_delete=models.PROTECT, related_name="products", db_index=True)
    product_type = models.CharField(max_length=20, choices=CATALOG_DEFAULT_PRODUCT_TYPE.__class__.choices, default=CATALOG_DEFAULT_PRODUCT_TYPE, db_index=True)
    status = models.CharField(max_length=20, choices=CATALOG_DEFAULT_STATUS.__class__.choices, default=CATALOG_DEFAULT_STATUS, db_index=True)
    lifecycle_stage = models.CharField(max_length=20, blank=True, default="", db_index=True)
    is_stock_tracked = models.BooleanField(default=True, db_index=True)
    is_purchasable = models.BooleanField(default=True, db_index=True)
    is_sellable = models.BooleanField(default=True, db_index=True)
    is_featured = models.BooleanField(default=False)
    low_stock_threshold = models.DecimalField(max_digits=20, decimal_places=6, default=CATALOG_DEFAULT_LOW_STOCK_THRESHOLD, validators=[validate_non_negative_decimal])
    reorder_point = models.DecimalField(max_digits=20, decimal_places=6, default=CATALOG_DEFAULT_REORDER_POINT, validators=[validate_non_negative_decimal])
    reorder_quantity = models.DecimalField(max_digits=20, decimal_places=6, default=CATALOG_DEFAULT_REORDER_QUANTITY, validators=[validate_positive_quantity])
    cost_price = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    sell_price = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    currency = models.CharField(max_length=8, blank=True, default="")
    weight = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    length = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    width = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    height = models.DecimalField(max_digits=20, decimal_places=6, default=0, validators=[validate_non_negative_decimal])
    tags = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ProductManager()

    class Meta:
        db_table = "catalog_product"
        ordering = ["name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "sku"], condition=models.Q(is_deleted=False), name="uniq_product_sku_per_tenant"),
            models.UniqueConstraint(fields=["tenant", "slug"], condition=models.Q(is_deleted=False), name="uniq_product_slug_per_tenant"),
            models.UniqueConstraint(fields=["tenant", "barcode"], condition=models.Q(is_deleted=False) & ~models.Q(barcode=""), name="uniq_product_barcode_per_tenant"),
            models.CheckConstraint(condition=models.Q(cost_price__gte=0), name="product_cost_price_non_negative"),
            models.CheckConstraint(condition=models.Q(sell_price__gte=0), name="product_sell_price_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "category", "is_deleted"]),
            models.Index(fields=["tenant", "status", "is_deleted"]),
            models.Index(fields=["tenant", "product_type", "is_deleted"]),
            models.Index(fields=["tenant", "is_stock_tracked", "is_deleted"]),
            models.Index(fields=["tenant", "is_purchasable", "is_deleted"]),
            models.Index(fields=["tenant", "is_sellable", "is_deleted"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.sku}"

    def save(self, *args, **kwargs):
        if not self.slug and self.name:
            self.slug = slugify(self.name)[:CATALOG_SLUG_MAX_LENGTH]
        if not self.sku:
            raise ValueError("SKU is required for a product.")
        super().save(*args, **kwargs)