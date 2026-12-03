from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.warehouse.constants import DEFAULT_WAREHOUSE_CODE_STRATEGY, DEFAULT_WAREHOUSE_VISIBILITY, WAREHOUSE_ADDRESS_MAX_LENGTH, WAREHOUSE_CITY_MAX_LENGTH, WAREHOUSE_CODE_MAX_LENGTH, WAREHOUSE_COUNTRY_MAX_LENGTH, WAREHOUSE_CURRENCY_MAX_LENGTH, WAREHOUSE_DESCRIPTION_MAX_LENGTH, WAREHOUSE_EMAIL_MAX_LENGTH, WAREHOUSE_LATITUDE_DECIMAL_PLACES, WAREHOUSE_LONGITUDE_DECIMAL_PLACES, WAREHOUSE_NAME_MAX_LENGTH, WAREHOUSE_PHONE_MAX_LENGTH, WAREHOUSE_POSTAL_CODE_MAX_LENGTH, WAREHOUSE_SLUG_MAX_LENGTH, WAREHOUSE_STATE_MAX_LENGTH, WAREHOUSE_TIMEZONE_MAX_LENGTH, WarehouseCodeStrategy, WarehouseStatus, WarehouseType, WarehouseVisibility
from apps.warehouse.managers.warehouse import WarehouseManager
from apps.warehouse.validators import phone_validator, validate_warehouse_code, validate_warehouse_name, validate_warehouse_slug


class Warehouse(TenantScopedModel):
    code = models.CharField(max_length=WAREHOUSE_CODE_MAX_LENGTH, validators=[validate_warehouse_code])
    slug = models.CharField(max_length=WAREHOUSE_SLUG_MAX_LENGTH, validators=[validate_warehouse_slug])
    name = models.CharField(max_length=WAREHOUSE_NAME_MAX_LENGTH, validators=[validate_warehouse_name])
    description = models.TextField(max_length=WAREHOUSE_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    warehouse_type = models.CharField(max_length=32, choices=WarehouseType.choices, default=WarehouseType.STANDARD)
    status = models.CharField(max_length=16, choices=WarehouseStatus.choices, default=WarehouseStatus.DRAFT, db_index=True)
    visibility = models.CharField(max_length=16, choices=WarehouseVisibility.choices, default=DEFAULT_WAREHOUSE_VISIBILITY)
    code_strategy = models.CharField(max_length=32, choices=WarehouseCodeStrategy.choices, default=DEFAULT_WAREHOUSE_CODE_STRATEGY)
    address_line_1 = models.CharField(max_length=WAREHOUSE_ADDRESS_MAX_LENGTH, blank=True, default="")
    address_line_2 = models.CharField(max_length=WAREHOUSE_ADDRESS_MAX_LENGTH, blank=True, default="")
    city = models.CharField(max_length=WAREHOUSE_CITY_MAX_LENGTH, blank=True, default="")
    state = models.CharField(max_length=WAREHOUSE_STATE_MAX_LENGTH, blank=True, default="")
    postal_code = models.CharField(max_length=WAREHOUSE_POSTAL_CODE_MAX_LENGTH, blank=True, default="")
    country = models.CharField(max_length=WAREHOUSE_COUNTRY_MAX_LENGTH, blank=True, default="")
    latitude = models.DecimalField(max_digits=10, decimal_places=WAREHOUSE_LATITUDE_DECIMAL_PLACES, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=WAREHOUSE_LONGITUDE_DECIMAL_PLACES, null=True, blank=True)
    phone = models.CharField(max_length=WAREHOUSE_PHONE_MAX_LENGTH, blank=True, default="", validators=[phone_validator])
    email = models.EmailField(max_length=WAREHOUSE_EMAIL_MAX_LENGTH, blank=True, default="")
    contact_name = models.CharField(max_length=WAREHOUSE_NAME_MAX_LENGTH, blank=True, default="")
    timezone = models.CharField(max_length=WAREHOUSE_TIMEZONE_MAX_LENGTH, blank=True, default="")
    currency = models.CharField(max_length=WAREHOUSE_CURRENCY_MAX_LENGTH, blank=True, default="")
    is_default = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)
    activated_at = models.DateTimeField(null=True, blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    objects = WarehouseManager()

    class Meta:
        db_table = "warehouse_warehouse"
        verbose_name = _("Warehouse")
        verbose_name_plural = _("Warehouses")
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=models.Q(is_deleted=False), name="uniq_warehouse_tenant_code_active"),
            models.UniqueConstraint(fields=["tenant", "slug"], condition=models.Q(is_deleted=False), name="uniq_warehouse_tenant_slug_active"),
            models.UniqueConstraint(fields=["tenant"], condition=models.Q(is_default=True, is_deleted=False), name="uniq_warehouse_default_per_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "warehouse_type"]),
            models.Index(fields=["tenant", "is_default"]),
            models.Index(fields=["tenant", "slug"]),
        ]

    def __str__(self):
        return f"{self.code} — {self.name}"

    @property
    def is_active_state(self):
        return self.status == WarehouseStatus.ACTIVE and not self.is_deleted

    @property
    def is_mutable_state(self):
        return self.status in (WarehouseStatus.DRAFT, WarehouseStatus.ACTIVE, WarehouseStatus.INACTIVE) and not self.is_deleted