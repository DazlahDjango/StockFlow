from apps.tenants.access.policies import _ACTION_ROLE_MATRIX, allowed_roles_for_action, can_perform_action, list_actions_for_role, policy_for


def describe_matrix():
    return {action: sorted(roles) for action, roles in _ACTION_ROLE_MATRIX.items()}