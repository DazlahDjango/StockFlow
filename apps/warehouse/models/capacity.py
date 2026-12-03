from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.warehouse.constants import CAPACITY_CUSTOM_UNIT_MAX_LENGTH, CAPACITY_NOTES_MAX_LENGTH, CapacityUnit
from apps.warehouse.managers.capacity import CapacityManager
from apps.warehouse.validators import validate_capacity_value


class WarehouseCapacity(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.CASCADE, related_name="capacities")
    location = models.ForeignKey("warehouse.Location", null=True, blank=True, on_delete=models.CASCADE, related_name="capacities")
    unit = models.CharField(max_length=16, choices=CapacityUnit.choices, default=CapacityUnit.UNIT)
    custom_unit = models.CharField(max_length=CAPACITY_CUSTOM_UNIT_MAX_LENGTH, blank=True, default="")
    capacity = models.DecimalField(max_digits=18, decimal_places=4, validators=[validate_capacity_value])
    used = models.DecimalField(max_digits=18, decimal_places=4, default=0, validators=[validate_capacity_value])
    is_enabled = models.BooleanField(default=True)
    notes = models.CharField(max_length=CAPACITY_NOTES_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)

    objects = CapacityManager()

    class Meta:
        db_table = "warehouse_capacity"
        verbose_name = _("Warehouse Capacity")
        verbose_name_plural = _("Warehouse Capacities")
        ordering = ["warehouse", "location", "unit"]
        constraints = [
            models.UniqueConstraint(fields=["warehouse", "location", "unit", "custom_unit"], condition=models.Q(is_deleted=False), name="uniq_capacity_scope_unit_active"),
            models.CheckConstraint(condition=models.Q(capacity__gte=0), name="capacity_non_negative"),
            models.CheckConstraint(condition=models.Q(used__gte=0), name="capacity_used_non_negative"),
            models.CheckConstraint(condition=models.Q(used__lte=models.F("capacity")), name="capacity_used_within_capacity"),
        ]
        indexes = [
            models.Index(fields=["tenant", "warehouse", "is_enabled"]),
            models.Index(fields=["tenant", "location"]),
        ]

    def __str__(self):
        scope = f"loc:{self.location_id}" if self.location_id else "warehouse"
        return f"{self.warehouse_id}:{scope}:{self.unit}"