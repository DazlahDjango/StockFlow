from django.db import models

from apps.common.querysets import TenantScopedQuerySet


class TenantScopedManager(models.Manager.from_queryset(TenantScopedQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)