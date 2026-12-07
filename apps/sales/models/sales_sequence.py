# apps/sales/models/sales_sequence.py

from django.db import models

from apps.common.models.timestamped import TimeStampedModel
from apps.sales.managers.sales_policy import SalesPolicyManager


class SalesSequence(TimeStampedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.PROTECT, related_name="+", db_index=True)
    key = models.CharField(max_length=64, db_index=True)
    prefix = models.CharField(max_length=16, blank=True, default="")
    current_value = models.BigIntegerField(default=0)
    padding = models.PositiveSmallIntegerField(default=6)
    reset_policy = models.CharField(max_length=16, default="never")
    last_reset_at = models.DateTimeField(null=True, blank=True)

    objects = SalesPolicyManager()

    class Meta:
        db_table = "sales_sequence"
        ordering = ["key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "key"], name="uniq_sales_sequence_tenant_key"),
        ]
        indexes = [
            models.Index(fields=["tenant", "key"]),
        ]

    def __str__(self):
        return f"{self.tenant_id}:{self.key}:{self.current_value}"