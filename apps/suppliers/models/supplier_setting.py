# apps/suppliers/models/supplier_setting.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.managers.supplier_setting import SupplierSettingManager


class SupplierSetting(TenantScopedModel):
    key = models.CharField(max_length=64, choices=SupplierSettingKey.choices, db_index=True)
    value = models.JSONField(default=dict, blank=True)
    is_enabled = models.BooleanField(default=True, db_index=True)
    description = models.TextField(blank=True, default="")

    objects = SupplierSettingManager()

    class Meta:
        db_table = "suppliers_supplier_setting"
        verbose_name = "Supplier Setting"
        verbose_name_plural = "Supplier Settings"
        ordering = ["key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "key"], condition=models.Q(is_deleted=False), name="uniq_supplier_setting_tenant_key_active"),
        ]
        indexes = [
            models.Index(fields=["tenant", "key"]),
            models.Index(fields=["tenant", "is_enabled"]),
        ]

    def __str__(self):
        return f"{self.key} = {self.value}"

    def save(self, *args, **kwargs):
        if self.value in (None, "") and self.key in SUPPLIER_DEFAULT_SETTINGS:
            self.value = SUPPLIER_DEFAULT_SETTINGS[self.key]
        super().save(*args, **kwargs)