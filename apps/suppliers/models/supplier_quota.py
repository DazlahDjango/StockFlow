# apps/suppliers/models/supplier_quota.py

from django.core.validators import MinValueValidator
from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import SUPPLIER_DEFAULT_QUOTAS, SupplierQuotaKey
from apps.suppliers.managers.supplier_quota import SupplierQuotaManager


class SupplierQuota(TenantScopedModel):
    key = models.CharField(max_length=64, choices=SupplierQuotaKey.choices, db_index=True)
    limit = models.PositiveBigIntegerField(default=0, validators=[MinValueValidator(0)])
    used = models.PositiveBigIntegerField(default=0, validators=[MinValueValidator(0)])
    description = models.TextField(blank=True, default="")

    objects = SupplierQuotaManager()

    class Meta:
        db_table = "suppliers_supplier_quota"
        verbose_name = "Supplier Quota"
        verbose_name_plural = "Supplier Quotas"
        ordering = ["key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "key"], condition=models.Q(is_deleted=False), name="uniq_supplier_quota_tenant_key_active"),
        ]
        indexes = [
            models.Index(fields=["tenant", "key"]),
        ]

    def __str__(self):
        return f"{self.key}: {self.used}/{self.limit}"

    def save(self, *args, **kwargs):
        if not self.limit and self.key in SUPPLIER_DEFAULT_QUOTAS:
            self.limit = SUPPLIER_DEFAULT_QUOTAS[self.key]
        super().save(*args, **kwargs)

    @property
    def remaining(self):
        if not self.limit:
            return None
        return max(self.limit - self.used, 0)

    @property
    def is_exceeded(self):
        if not self.limit:
            return False
        return self.used >= self.limit