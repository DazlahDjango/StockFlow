from apps.accounts.managers.base import SoftDeleteManager, AllObjectsManager
from apps.accounts.querysets.permission import PermissionQuerySet


class PermissionManager(SoftDeleteManager.from_queryset(PermissionQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def system(self):
        return self.get_queryset().system()

    def custom_for_tenant(self, tenant):
        return self.get_queryset().custom_for_tenant(tenant)

    def by_code(self, code):
        return self.get_queryset().by_code(code)

    def by_codes(self, codes):
        return self.get_queryset().by_codes(codes)

    def by_resource(self, resource):
        return self.get_queryset().by_resource(resource)

    def by_action(self, action):
        return self.get_queryset().by_action(action)

    def by_resource_action(self, resource, action):
        return self.get_queryset().by_resource_action(resource, action)


class AllObjectsPermissionManager(AllObjectsManager.from_queryset(PermissionQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def system(self):
        return self.get_queryset().system()

    def custom_for_tenant(self, tenant):
        return self.get_queryset().custom_for_tenant(tenant)

    def by_code(self, code):
        return self.get_queryset().by_code(code)

    def by_codes(self, codes):
        return self.get_queryset().by_codes(codes)

    def by_resource(self, resource):
        return self.get_queryset().by_resource(resource)

    def by_action(self, action):
        return self.get_queryset().by_action(action)

    def by_resource_action(self, resource, action):
        return self.get_queryset().by_resource_action(resource, action)