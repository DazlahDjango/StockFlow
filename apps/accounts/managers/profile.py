from apps.accounts.managers.base import SoftDeleteManager
from apps.accounts.querysets.profile import UserProfileQuerySet


class UserProfileManager(SoftDeleteManager.from_queryset(UserProfileQuerySet)):
    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_user_id(self, user_id):
        return self.get_queryset().by_user_id(user_id)

    def with_avatar(self):
        return self.get_queryset().with_avatar()

    def without_avatar(self):
        return self.get_queryset().without_avatar()