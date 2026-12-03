from apps.warehouse.managers.base import WarehouseScopedManager
from apps.warehouse.querysets.settings import SettingsQuerySet


class SettingsManager(WarehouseScopedManager.from_queryset(SettingsQuerySet)):
    pass