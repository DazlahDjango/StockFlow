# apps/suppliers/api/throttles.py

from rest_framework.throttling import SimpleRateThrottle, UserRateThrottle

__all__ = [
    "SupplierAnonRateThrottle",
    "SupplierBurstRateThrottle",
    "SupplierExportRateThrottle",
    "SupplierImportRateThrottle",
    "SupplierSensitiveRateThrottle",
    "SupplierUserRateThrottle",
]


class SupplierUserRateThrottle(UserRateThrottle):
    scope = "sup--user"


class SupplierAnonRateThrottle(SimpleRateThrottle):
    scope = "sup--anon"

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            return None
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class SupplierBurstRateThrottle(SimpleRateThrottle):
    scope = "sup--burst"

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            tenant_id = getattr(getattr(request, "tenant", None), "pk", None)
            if tenant_id is not None:
                return self.cache_format % {"scope": self.scope, "ident": f"tenant:{tenant_id}:user:{request.user.pk}"}
            return self.cache_format % {"scope": self.scope, "ident": f"user:{request.user.pk}"}
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class SupplierExportRateThrottle(SimpleRateThrottle):
    scope = "sup--export"

    def get_cache_key(self, request, view):
        tenant_id = getattr(getattr(request, "tenant", None), "pk", None)
        if tenant_id is not None:
            return self.cache_format % {"scope": self.scope, "ident": f"tenant:{tenant_id}"}
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class SupplierImportRateThrottle(SimpleRateThrottle):
    scope = "sup--import"

    def get_cache_key(self, request, view):
        tenant_id = getattr(getattr(request, "tenant", None), "pk", None)
        if tenant_id is not None:
            return self.cache_format % {"scope": self.scope, "ident": f"tenant:{tenant_id}"}
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class SupplierSensitiveRateThrottle(SimpleRateThrottle):
    scope = "sup--sensitive"

    def get_cache_key(self, request, view):
        if request.user and request.user.is_authenticated:
            tenant_id = getattr(getattr(request, "tenant", None), "pk", None)
            if tenant_id is not None:
                return self.cache_format % {"scope": self.scope, "ident": f"tenant:{tenant_id}:user:{request.user.pk}"}
            return self.cache_format % {"scope": self.scope, "ident": f"user:{request.user.pk}"}
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}