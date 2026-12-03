# apps/catalog/models/product_attribute.py

from django.db import models

from apps.catalog.constants import (
    CATALOG_ATTRIBUTE_CODE_MAX_LENGTH,
    CATALOG_ATTRIBUTE_VALUE_MAX_LENGTH,
    CATALOG_DEFAULT_ATTRIBUTE_SCOPE,
    CATALOG_DEFAULT_STATUS,
    CATALOG_NAME_MAX_LENGTH,
)
from apps.catalog.managers.product_attribute import ProductAttributeManager, ProductAttributeValueManager
from apps.catalog.validators import validate_attribute_code, validate_catalog_name
from apps.common.models.tenant_scoped import TenantScopedModel


class ProductAttribute(TenantScopedModel):
    name = models.CharField(max_length=CATALOG_NAME_MAX_LENGTH, validators=[validate_catalog_name])
    code = models.CharField(max_length=CATALOG_ATTRIBUTE_CODE_MAX_LENGTH, validators=[validate_attribute_code], db_index=True)
    description = models.TextField(blank=True, default="")
    scope = models.CharField(max_length=20, choices=CATALOG_DEFAULT_ATTRIBUTE_SCOPE.__class__.choices, default=CATALOG_DEFAULT_ATTRIBUTE_SCOPE, db_index=True)
    value_type = models.CharField(max_length=20, choices=[], db_index=True)
    status = models.CharField(max_length=20, choices=CATALOG_DEFAULT_STATUS.__class__.choices, default=CATALOG_DEFAULT_STATUS, db_index=True)
    is_required = models.BooleanField(default=False)
    is_filterable = models.BooleanField(default=False)
    is_variant_defining = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    default_value = models.CharField(max_length=CATALOG_ATTRIBUTE_VALUE_MAX_LENGTH, blank=True, default="")
    allowed_values = models.JSONField(null=True, blank=True)
    validation_rules = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ProductAttributeManager()

    class Meta:
        db_table = "catalog_product_attribute"
        ordering = ["scope", "display_order", "name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=models.Q(is_deleted=False), name="uniq_attribute_code_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "scope", "is_deleted"]),
            models.Index(fields=["tenant", "status", "is_deleted"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.code}"


class ProductAttributeValue(TenantScopedModel):
    attribute = models.ForeignKey("catalog.ProductAttribute", on_delete=models.PROTECT, related_name="values", db_index=True)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.CASCADE, related_name="attribute_values", db_index=True)
    variant = models.ForeignKey("catalog.ProductVariant", null=True, blank=True, on_delete=models.CASCADE, related_name="attribute_values", db_index=True)
    value_text = models.TextField(blank=True, default="")
    value_number = models.DecimalField(max_digits=20, decimal_places=6, null=True, blank=True)
    value_boolean = models.BooleanField(null=True, blank=True)
    value_date = models.DateField(null=True, blank=True)
    value_datetime = models.DateTimeField(null=True, blank=True)
    value_json = models.JSONField(null=True, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(null=True, blank=True)

    objects = ProductAttributeValueManager()

    class Meta:
        db_table = "catalog_product_attribute_value"
        ordering = ["attribute__display_order", "display_order", "id"]
        constraints = [
            models.CheckConstraint(condition=~(models.Q(product__isnull=True) & models.Q(variant__isnull=True)), name="attribute_value_requires_product_or_variant"),
            models.CheckConstraint(condition=~(models.Q(product__isnull=False) & models.Q(variant__isnull=False)), name="attribute_value_not_both_product_and_variant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "product", "is_deleted"]),
            models.Index(fields=["tenant", "variant", "is_deleted"]),
            models.Index(fields=["tenant", "attribute", "is_deleted"]),
        ]

    def __str__(self):
        owner = f"product={self.product_id}" if self.product_id else f"variant={self.variant_id}"
        return f"{self.tenant_id}:{self.attribute_id}:{owner}"