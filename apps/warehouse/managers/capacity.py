from apps.warehouse.managers.base import WarehouseScopedManager
from apps.warehouse.querysets.capacity import CapacityQuerySet


class CapacityManager(WarehouseScopedManager.from_queryset(CapacityQuerySet)):
    pass