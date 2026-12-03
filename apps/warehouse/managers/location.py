from apps.warehouse.managers.base import WarehouseScopedManager
from apps.warehouse.querysets.location import LocationQuerySet


class LocationManager(WarehouseScopedManager.from_queryset(LocationQuerySet)):
    pass