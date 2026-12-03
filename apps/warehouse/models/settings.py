from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.warehouse.constants import DEFAULT_LOCATION_CAPACITY_ENFORCEMENT, DEFAULT_LOCATION_CODE_STRATEGY, LocationCapacityEnforcement, LocationCodeStrategy
from apps.warehouse.managers.settings import SettingsManager
from apps.warehouse.validators import validate_settings_custom_keys


class WarehouseSettings(TenantScopedModel):
    warehouse = models.OneToOneField("warehouse.Warehouse", on_delete=models.CASCADE, related_name="settings")
    allow_negative_stock = models.BooleanField(default=False)
    require_location_on_movement = models.BooleanField(default=True)
    require_bin_on_movement = models.BooleanField(default=False)
    require_assignment_for_operations = models.BooleanField(default=True)
    location_capacity_enforcement = models.CharField(max_length=16, choices=LocationCapacityEnforcement.choices, default=DEFAULT_LOCATION_CAPACITY_ENFORCEMENT)
    location_code_strategy = models.CharField(max_length=32, choices=LocationCodeStrategy.choices, default=DEFAULT_LOCATION_CODE_STRATEGY)
    default_receiving_location = models.ForeignKey("warehouse.Location", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    default_dispatch_location = models.ForeignKey("warehouse.Location", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    default_returns_location = models.ForeignKey("warehouse.Location", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    default_quarantine_location = models.ForeignKey("warehouse.Location", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    barcode_prefix = models.CharField(max_length=32, blank=True, default="")
    label_template = models.CharField(max_length=64, blank=True, default="")
    operating_hours = models.JSONField(default=dict, blank=True)
    custom_labels = models.JSONField(default=dict, blank=True)
    custom_units = models.JSONField(default=dict, blank=True)
    custom_priorities = models.JSONField(default=dict, blank=True)
    custom_settings = models.JSONField(default=dict, blank=True, validators=[validate_settings_custom_keys])

    objects = SettingsManager()

    class Meta:
        db_table = "warehouse_settings"
        verbose_name = _("Warehouse Settings")
        verbose_name_plural = _("Warehouse Settings")
        constraints = [
            models.UniqueConstraint(fields=["warehouse"], condition=models.Q(is_deleted=False), name="uniq_settings_warehouse_active"),
        ]

    def __str__(self):
        return f"Settings — {self.warehouse_id}"