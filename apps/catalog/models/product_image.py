# apps/catalog/models/product_image.py

from django.db import models

from apps.catalog.constants import (
    CATALOG_IMAGE_ALT_MAX_LENGTH,
    CATALOG_IMAGE_URL_MAX_LENGTH,
)
from apps.catalog.managers.product_image import ProductImageManager
from apps.catalog.validators import validate_image_alt, validate_image_url
from apps.common.models.tenant_scoped import TenantScopedModel


class ProductImage(TenantScopedModel):
    product = models.ForeignKey("catalog.Product", on_delete=models.CASCADE, related_name="images", db_index=True)
    variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.CASCADE, related_name="images", db_index=True)
    url = models.CharField(max_length=CATALOG_IMAGE_URL_MAX_LENGTH, validators=[validate_image_url])
    alt_text = models.CharField(max_length=CATALOG_IMAGE_ALT_MAX_LENGTH, blank=True, default="", validators=[validate_image_alt])
    role = models.CharField(max_length=20, default="gallery", db_index=True)
    display_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False, db_index=True)
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    file_size = models.PositiveIntegerField(default=0)
    checksum = models.CharField(max_length=128, blank=True, default="", db_index=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ProductImageManager()

    class Meta:
        db_table = "catalog_product_image"
        ordering = ["product_id", "display_order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "product", "checksum"],
                condition=models.Q(is_deleted=False) & ~models.Q(checksum=""),
                name="uniq_image_checksum_per_product",
            ),
        ]
        indexes = [
            models.Index(fields=["tenant", "product", "is_deleted"]),
            models.Index(fields=["tenant", "variant", "is_deleted"]),
            models.Index(fields=["tenant", "role", "is_deleted"]),
            models.Index(fields=["tenant", "is_primary", "is_deleted"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.product_id}:{self.id}"