# apps/sales/api/throttles.py

from rest_framework.throttling import ScopedRateThrottle

__all__ = [
    "SalesReadThrottle",
    "SalesWriteThrottle",
    "SalesSensitiveThrottle",
    "SalesExportThrottle",
    "SalesPublicThrottle",
]


class SalesReadThrottle(ScopedRateThrottle):
    scope = "sal-read"


class SalesWriteThrottle(ScopedRateThrottle):
    scope = "sal-write"


class SalesSensitiveThrottle(ScopedRateThrottle):
    scope = "sal-sensitive"


class SalesExportThrottle(ScopedRateThrottle):
    scope = "sal-export"


class SalesPublicThrottle(ScopedRateThrottle):
    scope = "sal-public"