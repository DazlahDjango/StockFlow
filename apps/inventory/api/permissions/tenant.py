from apps.accounts.access.assertions import Assertions as AccountAssertions
from apps.inventory.api.permissions.base import InventoryBasePermission

__all__ = ["BelongsToActiveTenant", "TenantScopedObjectMixin"]


class BelongsToActiveTenant(InventoryBasePermission):
    code = "tenant_access_denied"
    message = "Record does not belong to the active tenant."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        return True

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        tenant_id = getattr(obj, "tenant_id", None)
        if tenant_id is None:
            return self.deny(code="tenant_context_missing", message="Record has no tenant.")
        try:
            AccountAssertions.assert_same_tenant(actor, tenant_id)
        except Exception:
            return self.deny()
        return True


class TenantScopedObjectMixin:
    def filter_by_tenant(self, queryset, request):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return queryset.none()
        return queryset.for_tenant(actor.tenant_id)