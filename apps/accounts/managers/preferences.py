from apps.accounts.managers.base import SoftDeleteManager
from apps.accounts.querysets.preferences import UserPreferencesQuerySet


class UserPreferencesManager(SoftDeleteManager.from_queryset(UserPreferencesQuerySet)):
    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def security_alerts_enabled(self):
        return self.get_queryset().security_alerts_enabled()

    def marketing_enabled(self):
        return self.get_queryset().marketing_enabled()