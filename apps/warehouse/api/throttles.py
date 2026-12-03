from rest_framework.throttling import ScopedRateThrottle, UserRateThrottle

__all__ = ["WarehouseBurstThrottle", "WarehouseExportThrottle", "WarehouseSustainedThrottle", "WarehouseWriteThrottle"]


class WarehouseBurstThrottle(UserRateThrottle):
    scope = "ware--burst"


class WarehouseSustainedThrottle(UserRateThrottle):
    scope = "ware--sustained"


class WarehouseWriteThrottle(ScopedRateThrottle):
    scope = "ware--write"


class WarehouseExportThrottle(ScopedRateThrottle):
    scope = "ware--export"