# apps/sales/api/throttles.py

from django.core.exceptions import ImproperlyConfigured
from rest_framework.settings import api_settings
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle

__all__ = [
    "SalesReadThrottle",
    "SalesWriteThrottle",
    "SalesSensitiveThrottle",
    "SalesExportThrottle",
    "SalesPublicThrottle",
]


class SalesScopedRateThrottle(ScopedRateThrottle):
    def get_rate(self):
        try:
            return api_settings.DEFAULT_THROTTLE_RATES[self.scope]
        except KeyError as exc:
            raise ImproperlyConfigured(f"No default throttle rate set for '{self.scope}' scope") from exc

    def allow_request(self, request, view):
        self.rate = self.get_rate()
        self.num_requests, self.duration = self.parse_rate(self.rate)
        return SimpleRateThrottle.allow_request(self, request, view)


class SalesReadThrottle(SalesScopedRateThrottle):
    scope = "sal-read"


class SalesWriteThrottle(SalesScopedRateThrottle):
    scope = "sal-write"


class SalesSensitiveThrottle(SalesScopedRateThrottle):
    scope = "sal-sensitive"


class SalesExportThrottle(SalesScopedRateThrottle):
    scope = "sal-export"


class SalesPublicThrottle(SalesScopedRateThrottle):
    scope = "sal-public"