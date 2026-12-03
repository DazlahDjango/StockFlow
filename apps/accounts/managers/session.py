from apps.accounts.managers.base import TenantScopedManager
from apps.accounts.querysets.session import SessionQuerySet


class SessionManager(TenantScopedManager.from_queryset(SessionQuerySet)):
    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def by_token_jti(self, jti):
        return self.get_queryset().by_token_jti(jti)

    def by_refresh_jti(self, jti):
        return self.get_queryset().by_refresh_jti(jti)

    def user_active_sessions(self, user):
        return self.get_queryset().user_active_sessions(user)

    def platform(self):
        return self.get_queryset().platform()