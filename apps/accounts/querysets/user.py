from django.db.models import Q
from django.utils import timezone
from apps.accounts.constants import UserStatus, UserType
from apps.accounts.querysets.base import SoftDeleteQuerySet



class UserQuerySet(SoftDeleteQuerySet):
    def active(self):
        return self.filter(is_active=True, is_deleted=False)

    def inactive(self):
        return self.filter(is_active=False, is_deleted=False)

    def by_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=email.strip())

    def by_username(self, username):
        if not username:
            return self.none()
        return self.filter(username__iexact=username.strip())

    def by_email_or_username(self, identifier):
        if not identifier:
            return self.none()
        cleaned = identifier.strip()
        return self.filter(Q(email__iexact=cleaned) | Q(username__iexact=cleaned))

    def verified(self):
        return self.filter(is_email_verified=True)

    def unverified(self):
        return self.filter(is_email_verified=False)

    def by_status(self, status):
        if status not in UserStatus.values:
            return self.none()
        return self.filter(status=status)

    def by_type(self, user_type):
        if user_type not in UserType.values:
            return self.none()
        return self.filter(user_type=user_type)

    def platform_users(self):
        return self.filter(user_type=UserType.PLATFORM)

    def platform_superadmins(self):
        return self.platform_users().filter(
            is_superuser=True,
            is_staff=True,
            is_active=True,
            is_deleted=False,
        ).exclude(status__in=(UserStatus.SUSPENDED, UserStatus.ARCHIVED, UserStatus.LOCKED))

    def tenant_users(self):
        return self.filter(user_type=UserType.TENANT)

    def with_mfa_enabled(self):
        return self.filter(is_mfa_enabled=True)

    def without_mfa(self):
        return self.filter(is_mfa_enabled=False)

    def locked(self):
        return self.filter(status=UserStatus.LOCKED)

    def suspended(self):
        return self.filter(status=UserStatus.SUSPENDED)

    def locked_until(self, when=None):
        when = when or timezone.now()
        return self.filter(locked_until__gt=when)

    def unlocked(self):
        return self.filter(Q(locked_until__isnull=True) | Q(locked_until__lte=timezone.now()))

    def staff(self):
        return self.filter(is_staff=True)

    def superusers(self):
        return self.filter(is_superuser=True)

    def search(self, term):
        if not term:
            return self
        cleaned = term.strip()
        return self.filter(Q(email__icontains=cleaned) | Q(username__icontains=cleaned) | Q(first_name__icontains=cleaned) | Q(last_name__icontains=cleaned))

    def with_profile(self):
        return self.select_related("profile")

    def with_preferences(self):
        return self.select_related("preferences")

    def with_memberships(self):
        return self.prefetch_related("tenant_memberships")

    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant_memberships__tenant=tenant, tenant_memberships__is_active=True)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_memberships__tenant_id=tenant_id, tenant_memberships__is_active=True)