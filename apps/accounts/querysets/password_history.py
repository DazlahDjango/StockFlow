from apps.accounts.querysets.base import SoftDeleteQuerySet


class PasswordHistoryQuerySet(SoftDeleteQuerySet):
    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def recent_for_user(self, user, limit):
        return self.by_user(user).alive().newest_first()[:limit]

    def newer_than(self, when):
        return self.filter(created_at__gte=when)

    def for_cleanup(self, retention_days):
        from django.utils import timezone
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        return self.filter(created_at__lt=cutoff)

    def with_user(self):
        return self.select_related("user")