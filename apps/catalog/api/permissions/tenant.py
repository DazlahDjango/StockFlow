# apps/catalog/api/permissions/tenant.py

from apps.catalog.api.permissions.base import CatalogBasePermission
from apps.catalog.access.actor import require_catalog_actor

__all__ = ["CatalogTenantPermission"]


class CatalogTenantPermission(CatalogBasePermission):
    message = "Tenant context is required for catalog operations."
    code = "catalog_tenant_required"

    def has_permission(self, request, view):
        if getattr(request, "tenant_id", None) is None and getattr(request, "tenant", None) is None:
            return self.deny(code="catalog_tenant_required", message="Tenant context is required.")
        actor = require_catalog_actor(request)
        request.catalog_actor = actor
        return True

    def has_object_permission(self, request, view, obj):
        tenant_id = getattr(request, "tenant_id", None) or getattr(getattr(request, "tenant", None), "id", None)
        obj_tenant_id = getattr(obj, "tenant_id", None)
        if tenant_id is None or obj_tenant_id is None or str(tenant_id) != str(obj_tenant_id):
            return self.deny(code="catalog_tenant_mismatch", message="Object does not belong to the active tenant.")
        return True