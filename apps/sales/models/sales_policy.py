# apps/sales/models/sales_policy.py

from django.db import models

from apps.common.models.timestamped import TimeStampedModel
from apps.sales.constants import SalesConfigKey
from apps.sales.managers.sales_policy import SalesPolicyManager


class SalesPolicy(TimeStampedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.PROTECT, related_name="sales_policies", db_index=True)
    key = models.CharField(max_length=64, choices=SalesConfigKey.choices, db_index=True)
    value = models.JSONField(default=dict, blank=True)
    group = models.CharField(max_length=64, blank=True, default="")
    description = models.TextField(blank=True, default="")
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_required = models.BooleanField(default=False)
    is_overridable = models.BooleanField(default=True)
    overridden_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    overridden_at = models.DateTimeField(null=True, blank=True)

    objects = SalesPolicyManager()

    class Meta:
        db_table = "sales_policy"
        ordering = ["group", "key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "key"], name="uniq_sales_policy_tenant_key"),
        ]
        indexes = [
            models.Index(fields=["tenant", "key"]),
            models.Index(fields=["tenant", "group"]),
            models.Index(fields=["tenant", "is_enabled"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.key}"