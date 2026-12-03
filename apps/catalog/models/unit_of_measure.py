# apps/catalog/models/unit_of_measure.py

from django.db import models

from apps.catalog.constants import CATALOG_DEFAULT_STATUS, CATALOG_DEFAULT_UOM_TYPE, CATALOG_NAME_MAX_LENGTH, CATALOG_UOM_CODE_MAX_LENGTH, CATALOG_UOM_SYMBOL_MAX_LENGTH
from apps.catalog.managers.unit_of_measure import UnitOfMeasureManager
from apps.catalog.validators import validate_catalog_name, validate_uom_code, validate_uom_symbol
from apps.common.models.tenant_scoped import TenantScopedModel


class UnitOfMeasure(TenantScopedModel):
    name = models.CharField(max_length=CATALOG_NAME_MAX_LENGTH, validators=[validate_catalog_name])
    code = models.CharField(max_length=CATALOG_UOM_CODE_MAX_LENGTH, validators=[validate_uom_code], db_index=True)
    symbol = models.CharField(max_length=CATALOG_UOM_SYMBOL_MAX_LENGTH, blank=True, default="", validators=[validate_uom_symbol])
    uom_type = models.CharField(max_length=20, choices=CATALOG_DEFAULT_UOM_TYPE.__class__.choices, default=CATALOG_DEFAULT_UOM_TYPE, db_index=True)
    status = models.CharField(max_length=20, choices=CATALOG_DEFAULT_STATUS.__class__.choices, default=CATALOG_DEFAULT_STATUS, db_index=True)
    is_base_unit = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)
    conversion_factor = models.DecimalField(max_digits=20, decimal_places=6, default=1)
    precision = models.PositiveSmallIntegerField(default=2)
    display_order = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(null=True, blank=True)

    objects = UnitOfMeasureManager()

    class Meta:
        db_table = "catalog_unit_of_measure"
        ordering = ["uom_type", "display_order", "name", "id"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=models.Q(is_deleted=False), name="uniq_uom_code_per_tenant"),
            models.CheckConstraint(condition=models.Q(conversion_factor__gt=0), name="uom_conversion_factor_positive"),
        ]
        indexes = [
            models.Index(fields=["tenant", "uom_type", "is_deleted"]),
            models.Index(fields=["tenant", "status", "is_deleted"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.code}"