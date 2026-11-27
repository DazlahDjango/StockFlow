from apps.inventory.api.permissions.base import InventoryBasePermission

__all__ = ["IsMovementOwner", "IsReservationOwner", "IsTransferActor"]


class IsMovementOwner(InventoryBasePermission):
    code = "movement_ownership_required"
    message = "You do not own this movement."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_superuser or actor.is_platform_admin:
            return True
        owner_id = getattr(obj, "created_by_id", None)
        if owner_id is None:
            return True
        return str(owner_id) == str(actor.user_id)


class IsReservationOwner(InventoryBasePermission):
    code = "reservation_ownership_required"
    message = "You do not own this reservation."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_superuser or actor.is_platform_admin:
            return True
        owner_id = getattr(obj, "created_by_id", None)
        if owner_id is None:
            return True
        return str(owner_id) == str(actor.user_id)


class IsTransferActor(InventoryBasePermission):
    code = "transfer_actor_required"
    message = "You are not a participant in this transfer."

    def has_object_permission(self, request, view, obj):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return self.deny(code="not_authenticated", message="Authentication required.")
        if actor.is_tenant_admin or actor.is_tenant_owner or actor.is_superuser or actor.is_platform_admin:
            return True
        for attribute in ("created_by_id", "updated_by_id"):
            value = getattr(obj, attribute, None)
            if value is not None and str(value) == str(actor.user_id):
                return True
        return self.deny()