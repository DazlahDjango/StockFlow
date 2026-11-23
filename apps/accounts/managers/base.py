from django.db import models

from apps.accounts.querysets.base import BaseQuerySet, SoftDeleteQuerySet, TenantScopedQuerySet


class BaseManager(models.Manager.from_queryset(BaseQuerySet)):
    pass


class SoftDeleteManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    def get_queryset(self):
        return super().get_queryset().alive()


class AllObjectsManager(models.Manager.from_queryset(SoftDeleteQuerySet)):
    pass


class TenantScopedManager(models.Manager.from_queryset(TenantScopedQuerySet)):
    def get_queryset(self):
        return super().get_queryset().alive()