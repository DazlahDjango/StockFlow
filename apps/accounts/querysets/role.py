from apps.accounts.constants import UserType
from apps.accounts.querysets.base import TenantScopedQuerySet


class RoleQuerySet(TenantScopedQuerySet):
    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)

    def by_codes(self, codes):
        cleaned = [c for c in (codes or []) if c]
        if not cleaned:
            return self.none()
        return self.filter(code__in=cleaned)

    def system_roles(self):
        return self.filter(is_system=True)

    def custom_roles(self):
        return self.filter(is_system=False)

    def default_roles(self):
        return self.filter(is_default=True)

    def for_user_type(self, user_type):
        if user_type not in UserType.values:
            return self.none()
        return self.filter(user_type=user_type)

    def platform_roles(self):
        return self.for_user_type(UserType.PLATFORM)

    def tenant_roles(self):
        return self.for_user_type(UserType.TENANT)

    def with_permissions(self):
        return self.prefetch_related("permissions")

    def with_memberships(self):
        return self.prefetch_related("memberships")

    def tenant_alive(self, tenant):
        return self.for_tenant(tenant).alive().filter(is_active=True)