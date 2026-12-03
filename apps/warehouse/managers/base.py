from django.db import models

from apps.warehouse.querysets.base import WarehouseScopedQuerySet


class WarehouseScopedManager(models.Manager.from_queryset(WarehouseScopedQuerySet)):
    pass