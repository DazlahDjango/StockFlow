from apps.warehouse.managers.base import WarehouseScopedManager
from apps.warehouse.querysets.warehouse import WarehouseQuerySet


class WarehouseManager(WarehouseScopedManager.from_queryset(WarehouseQuerySet)):
    pass