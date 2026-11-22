from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.common.models import TimeStampedModel
from apps.tenants.constants import QuotaKey
from apps.tenants.managers import QuotaManager


class TenantQuota(TimeStampedModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.CASCADE, related_name="quotas", db_index=True)
    key = models.CharField(_("key"), max_length=32, choices=QuotaKey.choices, db_index=True)
    limit = models.PositiveIntegerField(_("limit"))
    used = models.PositiveIntegerField(_("used"), default=0)

    objects = QuotaManager()

    class Meta:
        verbose_name = _("tenant quota")
        verbose_name_plural = _("tenant quotas")
        ordering = ["tenant_id", "key"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "key"], name="tenants_quota_tenant_key_unique"),
            models.CheckConstraint(condition=models.Q(used__gte=0), name="tenants_quota_used_non_negative"),
        ]
        indexes = [
            models.Index(fields=["tenant", "key"]),
        ]

    def __str__(self):
        return f"{self.key}:{self.used}/{self.limit}@{self.tenant_id}"