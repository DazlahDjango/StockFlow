from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.api.permissions.base import WarehouseScopedPermission

__all__ = [
    "CanAssignUsers",
    "CanRevokeAssignment",
    "CanSetPrimaryAssignment",
    "CanViewAssignments",
]


class _AssignmentPolicyPermission(WarehouseScopedPermission):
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


class CanViewAssignments(_AssignmentPolicyPermission):
    policy_code = "warehouse.assignment.view"
    code = "assignment_view_denied"
    message = "You do not have permission to view warehouse assignments."


class CanAssignUsers(_AssignmentPolicyPermission):
    policy_code = "warehouse.assignment.assign"
    code = "assignment_assign_denied"
    message = "You do not have permission to assign users to warehouses."


class CanRevokeAssignment(_AssignmentPolicyPermission):
    policy_code = "warehouse.assignment.revoke"
    code = "assignment_revoke_denied"
    message = "You do not have permission to revoke warehouse assignments."


class CanSetPrimaryAssignment(_AssignmentPolicyPermission):
    policy_code = "warehouse.assignment.set_primary"
    code = "assignment_set_primary_denied"
    message = "You do not have permission to set a primary warehouse assignment."