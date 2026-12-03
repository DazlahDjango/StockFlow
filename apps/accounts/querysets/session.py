from django.utils import timezone

from apps.accounts.constants import SessionStatus
from apps.accounts.querysets.base import TenantScopedQuerySet


class SessionQuerySet(TenantScopedQuerySet):
    def active(self):
        now = timezone.now()
        return self.filter(status=SessionStatus.ACTIVE, expires_at__gt=now, is_deleted=False)

    def expired(self):
        return self.filter(expires_at__lte=timezone.now())

    def revoked(self):
        return self.filter(status=SessionStatus.REVOKED)

    def logged_out(self):
        return self.filter(status=SessionStatus.LOGGED_OUT)

    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_token_jti(self, jti):
        if not jti:
            return self.none()
        return self.filter(token_jti=jti)

    def by_refresh_jti(self, jti):
        if not jti:
            return self.none()
        return self.filter(refresh_jti=jti)

    def by_device(self, device_id):
        if not device_id:
            return self.none()
        return self.filter(device_id=device_id)

    def by_ip(self, ip):
        if not ip:
            return self.none()
        return self.filter(ip_address=ip)

    def by_revoke_reason(self, reason):
        if not reason:
            return self.none()
        return self.filter(revoke_reason=reason)

    def user_active_sessions(self, user):
        return self.by_user(user).active().alive()

    def idle_expired(self, now=None):
        now = now or timezone.now()
        return self.filter(last_activity_at__lt=now - timezone.timedelta(seconds=0))

    def needing_cleanup(self, retention_days):
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        return self.filter(expires_at__lt=cutoff)

    def with_user(self):
        return self.select_related("user")

    def platform(self):
        return self.filter(tenant__isnull=True)