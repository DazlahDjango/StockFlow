from apps.accounts.managers.base import TenantScopedManager
from apps.accounts.querysets.mfa import MFADeviceQuerySet


class MFADeviceManager(TenantScopedManager.from_queryset(MFADeviceQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def by_type(self, mfa_type):
        return self.get_queryset().by_type(mfa_type)

    def primary_for_user(self, user):
        return self.get_queryset().primary_for_user(user)

    def user_active_devices(self, user):
        return self.get_queryset().user_active_devices(user)