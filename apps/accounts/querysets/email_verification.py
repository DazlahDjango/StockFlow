from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.querysets.base import SoftDeleteQuerySet


class EmailVerificationQuerySet(SoftDeleteQuerySet):
    def pending(self):
        return self.filter(status=VerificationStatus.PENDING)

    def verified(self):
        return self.filter(status=VerificationStatus.VERIFIED)

    def expired(self):
        return self.filter(status=VerificationStatus.EXPIRED)

    def revoked(self):
        return self.filter(status=VerificationStatus.REVOKED)

    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email.strip())

    def by_token_hash(self, token_hash):
        if not token_hash:
            return self.none()
        return self.filter(token_hash=token_hash)

    def usable(self):
        return self.pending().filter(expires_at__gt=timezone.now(), attempts__lt=5)

    def needing_cleanup(self, retention_days):
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        return self.filter(created_at__lt=cutoff)

    def with_user(self):
        return self.select_related("user")