from django.utils import timezone

from apps.accounts.constants import LoginAttemptResult
from apps.accounts.querysets.base import SoftDeleteQuerySet


class LoginAttemptQuerySet(SoftDeleteQuerySet):
    def successful(self):
        return self.filter(result=LoginAttemptResult.SUCCESS)

    def failed(self):
        return self.exclude(result=LoginAttemptResult.SUCCESS)

    def by_result(self, result):
        if result not in LoginAttemptResult.values:
            return self.none()
        return self.filter(result=result)

    def by_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email.strip())

    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_ip(self, ip):
        if not ip:
            return self.none()
        return self.filter(ip_address=ip)

    def by_user_agent(self, user_agent):
        if not user_agent:
            return self.none()
        return self.filter(user_agent__icontains=user_agent)

    def within_window(self, seconds):
        cutoff = timezone.now() - timezone.timedelta(seconds=seconds)
        return self.filter(created_at__gte=cutoff)

    def recent_failures_for_email(self, email, window_seconds):
        return self.by_email(email).failed().within_window(window_seconds)

    def recent_failures_for_ip(self, ip, window_seconds):
        return self.by_ip(ip).failed().within_window(window_seconds)

    def recent_failures_for_user(self, user, window_seconds):
        return self.by_user(user).failed().within_window(window_seconds)

    def needing_cleanup(self, retention_days):
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        return self.filter(created_at__lt=cutoff)

    def with_user(self):
        return self.select_related("user")