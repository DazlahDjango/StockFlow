from apps.accounts.managers.base import TenantScopedManager
from apps.accounts.querysets.api_key import APIKeyQuerySet


class APIKeyManager(TenantScopedManager.from_queryset(APIKeyQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def by_prefix(self, prefix):
        return self.get_queryset().by_prefix(prefix)

    def by_key_hash(self, key_hash):
        return self.get_queryset().by_key_hash(key_hash)

    def user_active_keys(self, user):
        return self.get_queryset().user_active_keys(user)

    def usable(self):
        return self.get_queryset().usable()