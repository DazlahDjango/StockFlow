from django.db import models

from apps.common.managers import TenantScopedManager
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class TenantScopedModel(TimeStampedModel, SoftDeleteModel):
    tenant = models.ForeignKey("tenants.Tenant", on_delete=models.PROTECT, related_name="+", db_index=True)

    objects = TenantScopedManager()

    class Meta:
        abstract = True