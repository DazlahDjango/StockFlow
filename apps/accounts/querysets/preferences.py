from apps.accounts.constants import NotificationCategory, NotificationChannel
from apps.accounts.querysets.base import SoftDeleteQuerySet


class UserPreferencesQuerySet(SoftDeleteQuerySet):
    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def with_channel_enabled(self, channel):
        if channel not in NotificationChannel.values:
            return self.none()
        return self.filter(enabled_channels__contains=[channel])

    def with_category_enabled(self, category):
        if category not in NotificationCategory.values:
            return self.none()
        return self.filter(enabled_categories__contains=[category])

    def security_alerts_enabled(self):
        return self.filter(security_alerts=True)

    def marketing_enabled(self):
        return self.filter(marketing_opt_in=True)

    def with_user(self):
        return self.select_related("user")