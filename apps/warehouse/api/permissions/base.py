from apps.accounts.api.permissions.base import BaseAPIPermission, IsAuthenticated

__all__ = [
    "WarehouseBasePermission",
    "WarehouseIsAuthenticated",
    "WarehouseScopedPermission",
    "WarehouseTenantPermission",
]


class WarehouseBasePermission(BaseAPIPermission):
    code = "warehouse_permission_denied"
    message = "You do not have permission to perform this warehouse action."

    def resolve_actor(self, request):
        from apps.warehouse.access.actor import resolve_warehouse_actor
        return resolve_warehouse_actor(request)

    def resolve_tenant(self, request):
        return getattr(request, "tenant", None)

    def resolve_warehouse(self, request):
        return getattr(request, "warehouse", None)

    def resolve_scope(self, request):
        return getattr(request, "warehouse_scope", frozenset())


class WarehouseIsAuthenticated(IsAuthenticated):
    pass


class WarehouseTenantPermission(WarehouseBasePermission):
    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny("not_authenticated", "Authentication required.")
        if self.resolve_tenant(request) is None:
            return self.deny("tenant_context_missing", "Tenant context is required.")
        return True


class WarehouseScopedPermission(WarehouseTenantPermission):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        warehouse = self.resolve_warehouse(request)
        if warehouse is None:
            return True
        scope = self.resolve_scope(request)
        if not scope:
            return True
        if warehouse.pk in scope:
            return True
        return self.deny("warehouse_scope_denied", "You are not assigned to the target warehouse.")