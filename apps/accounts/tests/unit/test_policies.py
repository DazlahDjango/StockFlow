from apps.accounts.access.policies import PolicyRegistry, Policy, ACCOUNT_EDIT, ROLE_ASSIGN


def test_policy_registry():
    assert PolicyRegistry.get("account.edit") is not None
    assert PolicyRegistry.get("nonexistent.policy") is None


def test_account_edit_policy():
    policy = PolicyRegistry.get("account.edit")
    assert policy.required_permissions == frozenset({"account.edit"})
    assert policy.allow_self is True


def test_role_assign_policy():
    policy = PolicyRegistry.get("account.role.assign")
    assert policy.requires_admin is True
    assert policy.required_permissions == frozenset({"account.role.assign"})