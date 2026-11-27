from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.inventory.api.permissions.base import InventoryBasePermission
from apps.inventory.middleware.warehouse_scope import WarehouseScopeMiddleware

__all__ = ["HasWarehouseScope", "WarehouseScopedQuerysetMixin"]


class HasWarehouseScope(InventoryBasePermission):
    code = "warehouse_scope_denied"
    message = "You do not have access to this warehouse."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        return True

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        warehouse = getattr(obj, "warehouse", None)
        if warehouse is None:
            return True
        try:
            AccountAssertions.assert_same_tenant(actor, warehouse.tenant_id)
        except Exception:
            return self.deny(code="tenant_access_denied", message="Warehouse belongs to another tenant.")
        return WarehouseScopeMiddleware.is_warehouse_allowed(request, warehouse)


class WarehouseScopedQuerysetMixin:
    warehouse_field = "warehouse_id"

    def filter_by_warehouse_scope(self, queryset, request):
        scope = WarehouseScopeMiddleware.get_scope(request)
        if scope is None:
            return queryset
        lookup = {f"{self.warehouse_field}__in": list(scope)}
        return queryset.filter(**lookup)