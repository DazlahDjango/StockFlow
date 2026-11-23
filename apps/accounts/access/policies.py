from dataclasses import dataclass, field
from enum import Enum


class PolicyDecision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    ABSTAIN = "abstain"


@dataclass(frozen=True)
class Policy:
    code: str
    description: str = ""
    required_permissions: frozenset = field(default_factory=frozenset)
    required_roles: frozenset = field(default_factory=frozenset)
    requires_owner: bool = False
    requires_admin: bool = False
    requires_platform_admin: bool = False
    allow_self: bool = False
    allow_superuser_bypass: bool = True

    def identity(self):
        return self.code.lower()


class PolicyRegistry:
    _POLICIES = {}

    @classmethod
    def register(cls, policy):
        cls._POLICIES[policy.identity()] = policy
        return policy

    @classmethod
    def get(cls, code):
        if not code:
            return None
        return cls._POLICIES.get(code.lower())

    @classmethod
    def all(cls):
        return dict(cls._POLICIES)

    @classmethod
    def clear(cls):
        cls._POLICIES.clear()


ACCOUNT_VIEW = PolicyRegistry.register(Policy(code="account.view", required_permissions=frozenset({"account.view"}), required_roles=frozenset(), allow_self=True))
ACCOUNT_EDIT = PolicyRegistry.register(Policy(code="account.edit", required_permissions=frozenset({"account.edit"}), allow_self=True))
ACCOUNT_DELETE = PolicyRegistry.register(Policy(code="account.delete", required_permissions=frozenset({"account.delete"}), requires_admin=True))
ACCOUNT_INVITE = PolicyRegistry.register(Policy(code="account.invite", required_permissions=frozenset({"account.invite"}), requires_admin=True))

SESSION_VIEW = PolicyRegistry.register(Policy(code="account.session.view", required_permissions=frozenset({"account.session.view"}), allow_self=True))
SESSION_REVOKE = PolicyRegistry.register(Policy(code="account.session.revoke", required_permissions=frozenset({"account.session.revoke"}), allow_self=True))

MFA_VIEW = PolicyRegistry.register(Policy(code="account.mfa.view", required_permissions=frozenset({"account.mfa.view"}), allow_self=True))
MFA_MANAGE = PolicyRegistry.register(Policy(code="account.mfa.manage", required_permissions=frozenset({"account.mfa.manage"}), allow_self=True))

API_KEY_VIEW = PolicyRegistry.register(Policy(code="account.api_key.view", required_permissions=frozenset({"account.api_key.view"}), allow_self=True))
API_KEY_CREATE = PolicyRegistry.register(Policy(code="account.api_key.create", required_permissions=frozenset({"account.api_key.create"}), allow_self=True))
API_KEY_REVOKE = PolicyRegistry.register(Policy(code="account.api_key.revoke", required_permissions=frozenset({"account.api_key.revoke"}), allow_self=True))

PROFILE_VIEW = PolicyRegistry.register(Policy(code="account.profile.view", required_permissions=frozenset({"account.profile.view"}), allow_self=True))
PROFILE_EDIT = PolicyRegistry.register(Policy(code="account.profile.edit", required_permissions=frozenset({"account.profile.edit"}), allow_self=True))

PREFERENCES_VIEW = PolicyRegistry.register(Policy(code="account.preferences.view", required_permissions=frozenset({"account.preferences.view"}), allow_self=True))
PREFERENCES_EDIT = PolicyRegistry.register(Policy(code="account.preferences.edit", required_permissions=frozenset({"account.preferences.edit"}), allow_self=True))

PASSWORD_CHANGE = PolicyRegistry.register(Policy(code="account.password.change", required_permissions=frozenset({"account.password.change"}), allow_self=True))
PASSWORD_RESET = PolicyRegistry.register(Policy(code="account.password.reset", required_permissions=frozenset({"account.password.reset"})))
EMAIL_VERIFICATION_MANAGE = PolicyRegistry.register(Policy(code="account.email_verification.manage", required_permissions=frozenset({"account.email_verification.manage"}), requires_admin=True))

ROLE_ASSIGN = PolicyRegistry.register(Policy(code="account.role.assign", required_permissions=frozenset({"account.role.assign"}), requires_admin=True))
ROLE_REVOKE = PolicyRegistry.register(Policy(code="account.role.revoke", required_permissions=frozenset({"account.role.revoke"}), requires_admin=True))
PERMISSION_ASSIGN = PolicyRegistry.register(Policy(code="account.permission.assign", required_permissions=frozenset({"account.permission.assign"}), requires_admin=True))
PERMISSION_REVOKE = PolicyRegistry.register(Policy(code="account.permission.revoke", required_permissions=frozenset({"account.permission.revoke"}), requires_admin=True))