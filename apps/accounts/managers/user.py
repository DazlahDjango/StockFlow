from django.contrib.auth.models import BaseUserManager
from django.utils import timezone

from apps.accounts.constants import UserStatus, UserType
from apps.accounts.querysets.user import UserQuerySet


class UserManager(BaseUserManager.from_queryset(UserQuerySet)):
    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Email is required.")
        email = self.normalize_email(email).lower().strip()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True
        extra_fields["is_active"] = True
        extra_fields["user_type"] = UserType.PLATFORM
        extra_fields["status"] = UserStatus.ACTIVE
        extra_fields["is_email_verified"] = True
        extra_fields.setdefault("email_verified_at", timezone.now())
        return self._create_user(email, password, **extra_fields)

    def create_platform_superadmin(self, email, password=None, **extra_fields):
        return self.create_superuser(email, password, **extra_fields)

    def platform_superadmins(self):
        return self.get_queryset().platform_superadmins()

    def get_by_natural_key(self, username):
        return self.get(email__iexact=username)

    def get_queryset(self):
        return super().get_queryset().alive()

    def active(self):
        return self.get_queryset().active()

    def by_email(self, email):
        return self.get_queryset().by_email(email)

    def by_username(self, username):
        return self.get_queryset().by_username(username)

    def by_email_or_username(self, identifier):
        return self.get_queryset().by_email_or_username(identifier)

    def verified(self):
        return self.get_queryset().verified()

    def unverified(self):
        return self.get_queryset().unverified()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def for_tenant_id(self, tenant_id):
        return self.get_queryset().for_tenant_id(tenant_id)

class AllObjectsUserManager(UserManager):
    def get_queryset(self):
        return super(UserManager, self).get_queryset()