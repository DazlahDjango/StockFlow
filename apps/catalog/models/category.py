# apps/catalog/models/category.py

from django.db import models
from django.utils.text import slugify

from apps.catalog.constants import CATALOG_DEFAULT_STATUS, CATALOG_NAME_MAX_LENGTH, CATALOG_SLUG_MAX_LENGTH
from apps.catalog.managers.category import CategoryManager
from apps.catalog.validators import validate_catalog_name, validate_catalog_slug
from apps.common.models.tenant_scoped import TenantScopedModel


class Category(TenantScopedModel):
    name = models.CharField(max_length=CATALOG_NAME_MAX_LENGTH, validators=[validate_catalog_name])
    slug = models.CharField(max_length=CATALOG_SLUG_MAX_LENGTH, validators=[validate_catalog_slug], db_index=True)
    description = models.TextField(blank=True, default="")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children", db_index=True)
    path = models.CharField(max_length=512, blank=True, default="", db_index=True)
    depth = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=CATALOG_DEFAULT_STATUS.__class__.choices, default=CATALOG_DEFAULT_STATUS, db_index=True)
    display_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    metadata = models.JSONField(null=True, blank=True)

    objects = CategoryManager()

    class Meta:
        db_table = "catalog_category"
        ordering = ["path", "display_order", "name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "slug"], condition=models.Q(is_deleted=False), name="uniq_category_slug_per_tenant"),
            models.CheckConstraint(condition=~models.Q(parent=models.F("id")), name="category_parent_not_self"),
        ]
        indexes = [
            models.Index(fields=["tenant", "parent", "is_deleted"]),
            models.Index(fields=["tenant", "status", "is_deleted"]),
            models.Index(fields=["tenant", "path"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.name}"

    def save(self, *args, **kwargs):
        if not self.slug and self.name:
            self.slug = slugify(self.name)[:CATALOG_SLUG_MAX_LENGTH]
        if self.parent_id:
            self.depth = (self.parent.depth if self.parent else 0) + 1
            self.path = f"{self.parent.path}{self.pk or 'new'}/" if self.parent else f"{self.pk or 'new'}/"
        else:
            self.depth = 0
            self.path = f"{self.pk or 'new'}/"
        super().save(*args, **kwargs)
        expected_path = f"{self.parent.path}{self.pk}/" if self.parent_id else f"{self.pk}/"
        if self.path != expected_path:
            self.path = expected_path
            super().save(update_fields=["path", "updated_at"])