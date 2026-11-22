from apps.common.constants import UserRole
from apps.tenants.constants import ADMIN_ROLES, MEMBER_ROLES, OWNER_ROLES


_ACTION_ROLE_MATRIX = {
    "tenant.view": frozenset(UserRole.values),
    "tenant.update": frozenset(OWNER_ROLES),
    "tenant.archive": frozenset(OWNER_ROLES),
    "tenant.transfer_ownership": frozenset(OWNER_ROLES),
    "membership.view": frozenset(MEMBER_ROLES | ADMIN_ROLES),
    "membership.invite": frozenset(ADMIN_ROLES),
    "membership.change_role": frozenset(ADMIN_ROLES),
    "membership.suspend": frozenset(ADMIN_ROLES),
    "membership.reactivate": frozenset(ADMIN_ROLES),
    "membership.remove": frozenset(ADMIN_ROLES),
    "domain.view": frozenset(MEMBER_ROLES | ADMIN_ROLES),
    "domain.add": frozenset(ADMIN_ROLES),
    "domain.verify": frozenset(ADMIN_ROLES),
    "domain.remove": frozenset(ADMIN_ROLES),
    "settings.view": frozenset(MEMBER_ROLES | ADMIN_ROLES),
    "settings.update": frozenset(ADMIN_ROLES),
}


def policy_for(action):
    return _ACTION_ROLE_MATRIX.get(action)


def allowed_roles_for_action(action):
    return _ACTION_ROLE_MATRIX.get(action, frozenset())


def can_perform_action(role, action):
    if role is None:
        return False
    allowed = _ACTION_ROLE_MATRIX.get(action)
    if allowed is None:
        return False
    return role in allowed

def list_actions_for_role(role):
    if role is None:
        return []
    return sorted(action for action in _ACTION_ROLE_MATRIX if role in _ACTION_ROLE_MATRIX[action])