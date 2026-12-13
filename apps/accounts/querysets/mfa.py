from django.utils import timezone

from apps.accounts.constants import MFAType
from apps.accounts.querysets.base import TenantScopedQuerySet


class MFADeviceQuerySet(TenantScopedQuerySet):
    def active(self):
        return self.filter(is_active=True, is_deleted=False)

    def by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def by_user_id(self, user_id):
        if user_id is None:
            return self.none()
        return self.filter(user_id=user_id)

    def by_type(self, mfa_type):
        if mfa_type not in MFAType.values:
            return self.none()
        return self.filter(mfa_type=mfa_type)

    def primary_for_user(self, user):
        return self.by_user(user).active().filter(is_primary=True)

    def totp_devices(self):
        return self.by_type(MFAType.TOTP)

    def email_devices(self):
        return self.by_type(MFAType.EMAIL)

    def sms_devices(self):
        return self.by_type(MFAType.SMS)

    def backup_code_devices(self):
        return self.by_type(MFAType.BACKUP_CODES)

    def confirmed(self):
        return self.filter(confirmed_at__isnull=False)

    def unconfirmed(self):
        return self.filter(confirmed_at__isnull=True)

    def user_active_devices(self, user):
        return self.by_user(user).active()

    def platform(self):
        return self.filter(tenant__isnull=True)

    def with_user(self):
        return self.select_related("user")