from apps.accounts.managers.base import TenantScopedManager
from apps.accounts.querysets.role import RoleQuerySet


class RoleManager(TenantScopedManager.from_queryset(RoleQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_code(self, code):
        return self.get_queryset().by_code(code)

    def by_codes(self, codes):
        return self.get_queryset().by_codes(codes)

    def system_roles(self):
        return self.get_queryset().system_roles()

    def custom_roles(self):
        return self.get_queryset().custom_roles()

    def default_roles(self):
        return self.get_queryset().default_roles()

    def platform_roles(self):
        return self.get_queryset().platform_roles()

    def tenant_roles(self):
        return self.get_queryset().tenant_roles()