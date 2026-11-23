from django.utils import timezone

from apps.accounts.constants import APIKeyStatus
from apps.accounts.querysets.base import TenantScopedQuerySet


class APIKeyQuerySet(TenantScopedQuerySet):
    def active(self):
        now = timezone.now()
        return self.filter(status=APIKeyStatus.ACTIVE, is_deleted=False).filter(expires_at__isnull=True).union(self.filter(status=APIKeyStatus.ACTIVE, is_deleted=False, expires_at__gt=now))

    def revoked(self):
        return self.filter(status=APIKeyStatus.REVOKED)

    def expired(self):
        return self.filter(expires_at__lte=timezone.now())

    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_prefix(self, prefix):
        if not prefix:
            return self.none()
        return self.filter(prefix=prefix)

    def by_key_hash(self, key_hash):
        if not key_hash:
            return self.none()
        return self.filter(key_hash=key_hash)

    def by_name(self, name):
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_scope(self, scope):
        if not scope:
            return self.none()
        return self.filter(scopes__contains=[scope])

    def user_active_keys(self, user):
        return self.by_user(user).active().alive()

    def usable(self):
        now = timezone.now()
        return self.active().filter(is_deleted=False).filter(expires_at__gt=now) | self.active().filter(is_deleted=False).filter(expires_at__isnull=True)

    def needing_cleanup(self, retention_days):
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        return self.filter(expires_at__lt=cutoff)

    def with_user(self):
        return self.select_related("user")

    def with_tenant(self):
        return self.select_related("tenant")