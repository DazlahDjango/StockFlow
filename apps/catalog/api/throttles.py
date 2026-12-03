# apps/catalog/api/throttles.py

from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle

__all__ = ["CatalogBurstRateThrottle", "CatalogSustainedRateThrottle", "CatalogWriteThrottle", "CatalogExportThrottle"]


class CatalogBurstRateThrottle(SimpleRateThrottle):
    scope = "cat--burst"

    def get_cache_key(self, request, view):
        if not request.user or not request.user.is_authenticated:
            ident = self.get_ident(request)
        else:
            ident = str(request.user.pk)
        tenant_id = getattr(request, "tenant_id", None) or getattr(getattr(request, "tenant", None), "id", None) or "no-tenant"
        return self.cache_format % {"scope": self.scope, "ident": f"{tenant_id}:{ident}"}


class CatalogSustainedRateThrottle(SimpleRateThrottle):
    scope = "cat--sustained"

    def get_cache_key(self, request, view):
        if not request.user or not request.user.is_authenticated:
            ident = self.get_ident(request)
        else:
            ident = str(request.user.pk)
        tenant_id = getattr(request, "tenant_id", None) or getattr(getattr(request, "tenant", None), "id", None) or "no-tenant"
        return self.cache_format % {"scope": self.scope, "ident": f"{tenant_id}:{ident}"}


class CatalogWriteThrottle(ScopedRateThrottle):
    scope = "cat--write"
    scope_attr = "catalog_write_scope"

    def allow_request(self, request, view):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        return super().allow_request(request, view)


class CatalogExportThrottle(SimpleRateThrottle):
    scope = "cat--export"

    def get_cache_key(self, request, view):
        if not request.user or not request.user.is_authenticated:
            ident = self.get_ident(request)
        else:
            ident = str(request.user.pk)
        tenant_id = getattr(request, "tenant_id", None) or getattr(getattr(request, "tenant", None), "id", None) or "no-tenant"
        return self.cache_format % {"scope": self.scope, "ident": f"{tenant_id}:{ident}"}