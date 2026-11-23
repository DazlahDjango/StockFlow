from apps.accounts.managers.base import SoftDeleteManager
from apps.accounts.querysets.login_attempt import LoginAttemptQuerySet


class LoginAttemptManager(SoftDeleteManager.from_queryset(LoginAttemptQuerySet)):
    def successful(self):
        return self.get_queryset().successful()

    def failed(self):
        return self.get_queryset().failed()

    def by_result(self, result):
        return self.get_queryset().by_result(result)

    def by_email(self, email):
        return self.get_queryset().by_email(email)

    def by_user(self, user):
        return self.get_queryset().by_user(user)

    def by_ip(self, ip):
        return self.get_queryset().by_ip(ip)

    def recent_failures_for_email(self, email, window_seconds):
        return self.get_queryset().recent_failures_for_email(email, window_seconds)

    def recent_failures_for_ip(self, ip, window_seconds):
        return self.get_queryset().recent_failures_for_ip(ip, window_seconds)

    def recent_failures_for_user(self, user, window_seconds):
        return self.get_queryset().recent_failures_for_user(user, window_seconds)