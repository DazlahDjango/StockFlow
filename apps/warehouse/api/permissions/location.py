from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.api.permissions.base import WarehouseScopedPermission

__all__ = [
    "CanArchiveLocation",
    "CanCreateLocation",
    "CanDeleteLocation",
    "CanMoveLocation",
    "CanSetDefaultLocation",
    "CanUpdateLocation",
    "CanViewLocation",
]


class _LocationPolicyPermission(WarehouseScopedPermission):
    policy_code = None

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        actor = self.resolve_actor(request)
        try:
            WarehouseAssertions.assert_policy(actor, self.policy_code)
        except Exception as exc:
            return self.deny(getattr(exc, "code", "permission_denied"), getattr(exc, "message", None))
        return True


class CanViewLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.view"
    code = "location_view_denied"
    message = "You do not have permission to view locations."


class CanCreateLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.create"
    code = "location_create_denied"
    message = "You do not have permission to create locations."


class CanUpdateLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.update"
    code = "location_update_denied"
    message = "You do not have permission to update locations."


class CanMoveLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.move"
    code = "location_move_denied"
    message = "You do not have permission to move locations."


class CanArchiveLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.archive"
    code = "location_archive_denied"
    message = "You do not have permission to archive locations."


class CanDeleteLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.delete"
    code = "location_delete_denied"
    message = "You do not have permission to delete locations."


class CanSetDefaultLocation(_LocationPolicyPermission):
    policy_code = "warehouse.location.set_default"
    code = "location_set_default_denied"
    message = "You do not have permission to set default locations."