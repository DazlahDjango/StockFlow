from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.warehouse.constants import LOCATION_BARCODE_MAX_LENGTH, LOCATION_CODE_MAX_LENGTH, LOCATION_DESCRIPTION_MAX_LENGTH, LOCATION_NAME_MAX_LENGTH, LOCATION_PATH_MAX_LENGTH, LOCATION_SLUG_MAX_LENGTH, LocationStatus, LocationType
from apps.warehouse.managers.location import LocationManager
from apps.warehouse.validators import validate_location_code, validate_location_name, validate_location_slug


class Location(TenantScopedModel):
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="locations")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    code = models.CharField(max_length=LOCATION_CODE_MAX_LENGTH, validators=[validate_location_code])
    slug = models.CharField(max_length=LOCATION_SLUG_MAX_LENGTH, validators=[validate_location_slug])
    name = models.CharField(max_length=LOCATION_NAME_MAX_LENGTH, validators=[validate_location_name])
    description = models.TextField(max_length=LOCATION_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    location_type = models.CharField(max_length=16, choices=LocationType.choices, default=LocationType.BIN, db_index=True)
    status = models.CharField(max_length=16, choices=LocationStatus.choices, default=LocationStatus.ACTIVE, db_index=True)
    path = models.CharField(max_length=LOCATION_PATH_MAX_LENGTH, db_index=True, blank=True, default="")
    depth = models.PositiveSmallIntegerField(default=0)
    sort_order = models.PositiveIntegerField(default=0)
    barcode = models.CharField(max_length=LOCATION_BARCODE_MAX_LENGTH, blank=True, default="")
    is_pickable = models.BooleanField(default=True)
    is_receivable = models.BooleanField(default=True)
    is_default_receiving = models.BooleanField(default=False)
    is_default_dispatch = models.BooleanField(default=False)
    is_default_returns = models.BooleanField(default=False)
    is_default_quarantine = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    objects = LocationManager()

    class Meta:
        db_table = "warehouse_location"
        verbose_name = _("Location")
        verbose_name_plural = _("Locations")
        ordering = ["warehouse", "path", "sort_order", "code"]
        constraints = [
            models.UniqueConstraint(fields=["warehouse", "code"], condition=models.Q(is_deleted=False), name="uniq_location_warehouse_code_active"),
            models.UniqueConstraint(fields=["warehouse", "slug"], condition=models.Q(is_deleted=False), name="uniq_location_warehouse_slug_active"),
            models.UniqueConstraint(fields=["warehouse", "barcode"], condition=models.Q(is_deleted=False) & ~models.Q(barcode=""), name="uniq_location_warehouse_barcode_active"),
            models.UniqueConstraint(fields=["warehouse"], condition=models.Q(is_default_receiving=True, is_deleted=False), name="uniq_location_default_receiving_per_warehouse"),
            models.UniqueConstraint(fields=["warehouse"], condition=models.Q(is_default_dispatch=True, is_deleted=False), name="uniq_location_default_dispatch_per_warehouse"),
            models.UniqueConstraint(fields=["warehouse"], condition=models.Q(is_default_returns=True, is_deleted=False), name="uniq_location_default_returns_per_warehouse"),
            models.UniqueConstraint(fields=["warehouse"], condition=models.Q(is_default_quarantine=True, is_deleted=False), name="uniq_location_default_quarantine_per_warehouse"),
        ]
        indexes = [
            models.Index(fields=["tenant", "warehouse", "status"]),
            models.Index(fields=["tenant", "warehouse", "location_type"]),
            models.Index(fields=["warehouse", "parent"]),
            models.Index(fields=["tenant", "barcode"]),
        ]

    def __str__(self):
        return f"{self.code} — {self.name}"

    @property
    def is_mutable_state(self):
        return self.status in (LocationStatus.ACTIVE, LocationStatus.INACTIVE) and not self.is_deleted