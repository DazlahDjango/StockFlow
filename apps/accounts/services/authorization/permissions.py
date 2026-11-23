from apps.accounts.exceptions import PermissionDeniedError
from apps.accounts.services.authorization.rbac import RBACService

ACCOUNT_PERMISSIONS = frozenset({
    "account.view",
    "account.edit",
    "account.delete",
    "account.invite",
    "account.role.assign",
    "account.role.revoke",
    "account.permission.assign",
    "account.permission.revoke",
    "account.session.view",
    "account.session.revoke",
    "account.mfa.view",
    "account.mfa.manage",
    "account.api_key.view",
    "account.api_key.create",
    "account.api_key.revoke",
    "account.profile.view",
    "account.profile.edit",
    "account.preferences.view",
    "account.preferences.edit",
    "account.password.change",
    "account.password.reset",
    "account.email_verification.manage",
})

SELF_PERMISSIONS = frozenset({
    "account.profile.view",
    "account.profile.edit",
    "account.preferences.view",
    "account.preferences.edit",
    "account.password.change",
    "account.session.view",
    "account.session.revoke",
    "account.mfa.view",
    "account.mfa.manage",
    "account.api_key.view",
    "account.api_key.create",
    "account.api_key.revoke",
})


class PermissionService:
    @staticmethod
    def is_known_permission(code):
        if not code:
            return False
        return code.lower() in ACCOUNT_PERMISSIONS

    @staticmethod
    def is_self_permission(code):
        if not code:
            return False
        return code.lower() in SELF_PERMISSIONS

    @staticmethod
    def check(context, permission):
        return RBACService.has_permission(context, permission)

    @staticmethod
    def check_any(context, permissions):
        return RBACService.has_any_permission(context, permissions)

    @staticmethod
    def check_all(context, permissions):
        return RBACService.has_all_permissions(context, permissions)

    @staticmethod
    def assert_permission(context, permission):
        RBACService.assert_permission(context, permission)

    @staticmethod
    def assert_self_or_permission(context, permission, target_user_id):
        if RBACService.is_admin(context):
            return
        if str(target_user_id) == str(context.user_id if context else ""):
            if PermissionService.is_self_permission(permission) or RBACService.has_permission(context, permission):
                return
            raise PermissionDeniedError(details={"required_permission": permission, "scope": "self"})
        raise PermissionDeniedError(message="You may only perform this action on your own account.")

    @staticmethod
    def resolve_effective_permissions(context):
        if context is None:
            return frozenset()
        if context.is_superuser or context.is_platform_admin:
            return ACCOUNT_PERMISSIONS
        effective = set(context.permission_codes_lower)
        if context.is_tenant_owner or context.is_tenant_admin:
            effective |= ACCOUNT_PERMISSIONS
        return frozenset(effective)

    @staticmethod
    def to_public_set(context):
        return sorted(PermissionService.resolve_effective_permissions(context))