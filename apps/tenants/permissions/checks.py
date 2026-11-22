from apps.tenants.permissions.roles import role_is_admin, role_is_owner
from apps.common.exceptions import PermissionDeniedError


def can(role, action):
    from apps.tenants.access.policies import can_perform_action
    return can_perform_action(role, action)


def assert_can(role, action):
    if not can(role, action):
        raise PermissionDeniedError(details={"action": action, "role": role})