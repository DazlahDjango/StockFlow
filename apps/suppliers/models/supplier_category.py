# apps/suppliers/models/supplier_category.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_CATEGORY_NAME_MAX_LENGTH,
    SUPPLIER_CATEGORY_SLUG_MAX_LENGTH,
)
from apps.suppliers.managers.supplier_category import SupplierCategoryManager
from apps.suppliers.validators import (
    normalize_slug,
    validate_category_description,
    validate_category_name,
    validate_category_slug,
)


class SupplierCategory(TenantScopedModel):
    name = models.CharField(max_length=SUPPLIER_CATEGORY_NAME_MAX_LENGTH, db_index=True)
    slug = models.SlugField(max_length=SUPPLIER_CATEGORY_SLUG_MAX_LENGTH, db_index=True)
    description = models.TextField(max_length=SUPPLIER_CATEGORY_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children", db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    sort_order = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierCategoryManager()

    class Meta:
        db_table = "suppliers_supplier_category"
        verbose_name = "Supplier Category"
        verbose_name_plural = "Supplier Categories"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "slug"], condition=models.Q(is_deleted=False), name="uniq_supplier_category_tenant_slug_active"),
        ]
        indexes = [
            models.Index(fields=["tenant", "is_active", "is_deleted"]),
            models.Index(fields=["tenant", "parent", "is_deleted"]),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        self.name = validate_category_name(self.name)
        if not self.slug:
            self.slug = normalize_slug(self.name)
        self.slug = validate_category_slug(self.slug)
        self.description = validate_category_description(self.description)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = normalize_slug(self.name)
        super().save(*args, **kwargs)