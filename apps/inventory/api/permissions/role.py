from apps.inventory.api.permissions.base import InventoryBasePermission

__all__ = ["HasInventoryRole", "HasInventoryPermission", "IsInventoryAdmin", "IsInventoryOwner"]


class HasInventoryRole(InventoryBasePermission):
    code = "inventory_role_missing"
    message = "Required inventory role missing."
    required_roles = frozenset()

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        required = getattr(view, "required_inventory_roles", self.required_roles)
        if not required:
            return True
        if actor.is_superuser or actor.is_platform_admin:
            return True
        return bool(actor.role_codes & frozenset(required))


class HasInventoryPermission(InventoryBasePermission):
    code = "inventory_permission_missing"
    message = "Required inventory permission missing."
    required_permissions = frozenset()

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        required = getattr(view, "required_inventory_permissions", self.required_permissions)
        if not required:
            return True
        if actor.is_superuser or actor.is_platform_admin:
            return True
        return bool(actor.permission_codes & frozenset(required))


class IsInventoryAdmin(InventoryBasePermission):
    code = "inventory_admin_required"
    message = "Inventory administrator privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        return bool(actor.is_tenant_admin or actor.is_tenant_owner or actor.is_platform_admin or actor.is_superuser)


class IsInventoryOwner(InventoryBasePermission):
    code = "inventory_owner_required"
    message = "Inventory owner privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        return bool(actor.is_tenant_owner or actor.is_platform_admin or actor.is_superuser)