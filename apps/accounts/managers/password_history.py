from apps.accounts.managers.base import SoftDeleteManager
from apps.accounts.querysets.password_history import PasswordHistoryQuerySet


class PasswordHistoryManager(SoftDeleteManager.from_queryset(PasswordHistoryQuerySet)):
    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def recent_for_user(self, user, limit):
        return self.get_queryset().recent_for_user(user, limit)