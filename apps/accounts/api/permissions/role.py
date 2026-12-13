from apps.accounts.api.permissions.base import BaseAPIPermission


class HasAnyRole(BaseAPIPermission):
    code = "role_required"
    message = "You do not have the required role."

    def __init__(self, *roles, code=None, message=None):
        self.roles = frozenset(r.lower() for r in roles if r)
        super().__init__(code=code, message=message)

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_superuser:
            return True
        if not self.roles:
            return False
        return bool(actor.role_codes and actor.role_codes & self.roles)


class HasPermission(BaseAPIPermission):
    code = "permission_required"
    message = "You do not have the required permission."

    def __init__(self, permission_code, code=None, message=None):
        self.permission_code = permission_code
        super().__init__(code=code, message=message)

    def __call__(self):
        return self

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if not self.permission_code:
            return False
        from apps.accounts.services.authorization.permissions import PermissionService

        return self.permission_code.lower() in PermissionService.resolve_effective_permissions(
            actor.to_access_context()
        )


class HasAnyPermission(BaseAPIPermission):
    code = "permission_required"
    message = "You do not have any of the required permissions."

    def __init__(self, *permission_codes, code=None, message=None):
        self.permission_codes = frozenset(c.lower() for c in permission_codes if c)
        super().__init__(code=code, message=message)

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_superuser or actor.is_platform_admin:
            return True
        if not self.permission_codes:
            return False
        return bool(actor.permission_codes & self.permission_codes)


class HasAllPermissions(BaseAPIPermission):
    code = "permission_required"
    message = "You are missing one or more required permissions."

    def __init__(self, *permission_codes, code=None, message=None):
        self.permission_codes = frozenset(c.lower() for c in permission_codes if c)
        super().__init__(code=code, message=message)

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        if actor.is_superuser or actor.is_platform_admin:
            return True
        if not self.permission_codes:
            return False
        return self.permission_codes.issubset(actor.permission_codes)


class IsTenantAdmin(BaseAPIPermission):
    code = "not_tenant_admin"
    message = "Tenant administrator privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        return bool(actor.is_tenant_admin or actor.is_tenant_owner or actor.is_superuser or actor.is_platform_admin)


class IsTenantOwner(BaseAPIPermission):
    code = "not_tenant_owner"
    message = "Tenant owner privileges required."

    def has_permission(self, request, view):
        actor = self.resolve_actor(request)
        if actor is None or not actor.is_authenticated:
            return False
        return bool(actor.is_tenant_owner or actor.is_superuser or actor.is_platform_admin)