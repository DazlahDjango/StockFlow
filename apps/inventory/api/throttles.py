from rest_framework.throttling import ScopedRateThrottle, UserRateThrottle

__all__ = ["InventoryUserThrottle", "InventoryReadThrottle", "InventoryWriteThrottle", "InventoryPostingThrottle", "InventoryReconciliationThrottle", "InventoryExportThrottle"]


class InventoryUserThrottle(UserRateThrottle):
    scope = "inv_user"


class InventoryReadThrottle(ScopedRateThrottle):
    scope = "inv_read"


class InventoryWriteThrottle(ScopedRateThrottle):
    scope = "inv_write"


class InventoryPostingThrottle(ScopedRateThrottle):
    scope = "inv_posting"


class InventoryReconciliationThrottle(ScopedRateThrottle):
    scope = "inv_reconciliation"


class InventoryExportThrottle(ScopedRateThrottle):
    scope = "inv_export"