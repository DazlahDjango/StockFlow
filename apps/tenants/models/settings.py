from django.db import models
from django.utils.translation import gettext_lazy as _
from apps.common.models import TimeStampedModel
from apps.tenants.managers import SettingsManager


class TenantSettings(TimeStampedModel):
    tenant = models.OneToOneField("tenants.Tenant", on_delete=models.CASCADE, related_name="settings")
    allow_negative_stock = models.BooleanField(default=False)
    require_po_approval = models.BooleanField(default=True)
    require_stock_adjustment_reason = models.BooleanField(default=True)
    default_warehouse_code = models.CharField(max_length=32, blank=True)
    po_approval_threshold = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    timezone = models.CharField(max_length=64, blank=True)
    currency = models.CharField(max_length=3, blank=True)
    locale = models.CharField(max_length=16, default="en")

    objects = SettingsManager()

    class Meta:
        verbose_name = _("tenant settings")
        verbose_name_plural = _("tenant settings")

    def __str__(self):
        return f"settings:{self.tenant_id}"