from dataclasses import dataclass, field

from apps.accounts.exceptions import PermissionDeniedError


@dataclass(frozen=True)
class AccessContext:
    user_id: str
    tenant_id: str
    membership_id: str
    role_codes: frozenset = field(default_factory=frozenset)
    permission_codes: frozenset = field(default_factory=frozenset)
    is_tenant_owner: bool = False
    is_tenant_admin: bool = False
    is_platform_admin: bool = False
    is_superuser: bool = False

    @property
    def role_codes_lower(self):
        return frozenset(code.lower() for code in self.role_codes)

    @property
    def permission_codes_lower(self):
        return frozenset(code.lower() for code in self.permission_codes)


class RBACService:
    @staticmethod
    def has_role(context, *roles):
        if context is None:
            return False
        if context.is_superuser:
            return True
        wanted = frozenset(r.lower() for r in roles if r)
        if not wanted:
            return False
        return bool(context.role_codes_lower & wanted)

    @staticmethod
    def has_any_role(context, roles):
        return RBACService.has_role(context, *roles)

    @staticmethod
    def has_all_roles(context, roles):
        if context is None:
            return False
        if context.is_superuser:
            return True
        wanted = frozenset(r.lower() for r in (roles or []) if r)
        if not wanted:
            return False
        return wanted.issubset(context.role_codes_lower)

    @staticmethod
    def has_permission(context, permission):
        if context is None:
            return False
        if context.is_superuser or context.is_platform_admin:
            return True
        if not permission:
            return False
        return permission.lower() in context.permission_codes_lower

    @staticmethod
    def has_any_permission(context, permissions):
        if context is None:
            return False
        if context.is_superuser or context.is_platform_admin:
            return True
        wanted = frozenset(p.lower() for p in (permissions or []) if p)
        if not wanted:
            return False
        return bool(context.permission_codes_lower & wanted)

    @staticmethod
    def has_all_permissions(context, permissions):
        if context is None:
            return False
        if context.is_superuser or context.is_platform_admin:
            return True
        wanted = frozenset(p.lower() for p in (permissions or []) if p)
        if not wanted:
            return False
        return wanted.issubset(context.permission_codes_lower)

    @staticmethod
    def is_owner(context):
        return bool(context and (context.is_tenant_owner or context.is_superuser))

    @staticmethod
    def is_admin(context):
        return bool(context and (context.is_tenant_admin or context.is_tenant_owner or context.is_superuser))

    @staticmethod
    def is_platform_admin(context):
        return bool(context and (context.is_platform_admin or context.is_superuser))

    @staticmethod
    def assert_role(context, *roles):
        if not RBACService.has_role(context, *roles):
            raise PermissionDeniedError(details={"required_roles": list(roles)})

    @staticmethod
    def assert_permission(context, permission):
        if not RBACService.has_permission(context, permission):
            raise PermissionDeniedError(details={"required_permission": permission})

    @staticmethod
    def assert_any_permission(context, permissions):
        if not RBACService.has_any_permission(context, permissions):
            raise PermissionDeniedError(details={"required_any_permission": list(permissions)})

    @staticmethod
    def assert_owner(context):
        if not RBACService.is_owner(context):
            raise PermissionDeniedError(message="Owner privileges required.")

    @staticmethod
    def assert_admin(context):
        if not RBACService.is_admin(context):
            raise PermissionDeniedError(message="Administrator privileges required.")

    @staticmethod
    def assert_platform_admin(context):
        if not RBACService.is_platform_admin(context):
            raise PermissionDeniedError(message="Platform administrator privileges required.")

    @staticmethod
    def assert_self_or_admin(context, target_user_id):
        if RBACService.is_admin(context):
            return
        if str(target_user_id) != str(context.user_id if context else ""):
            raise PermissionDeniedError(message="You may only perform this action on your own account.")