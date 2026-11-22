from django.contrib.auth.base_user import BaseUserManager

from apps.accounts.querysets import UserQuerySet
from apps.common.exceptions import BusinessRuleViolation, TenantContextMissing


class UserManager(BaseUserManager.from_queryset(UserQuerySet)):
    use_in_migrations = True

    def _normalize_email(self, email):
        if not email:
            raise BusinessRuleViolation("Email is required.", details={"field": "email"})
        return self.normalize_email(email).strip().lower()

    def _create(self, email, password, **extra_fields):
        if not email:
            raise BusinessRuleViolation("Email is required.", details={"field": "email"})
        email = self._normalize_email(email)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("is_verified", False)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create(email, password, **extra_fields)

    def create_staff_user(self, email, password=None, **extra_fields):
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = False
        return self._create(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True
        extra_fields["is_active"] = True
        if extra_fields.get("is_staff") is not True:
            raise BusinessRuleViolation("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise BusinessRuleViolation("Superuser must have is_superuser=True.")
        return self._create(email, password, **extra_fields)

    def get_by_natural_key(self, username):
        if not username:
            return self.get(email__iexact="")
        return self.get(email__iexact=username.strip().lower())

    def require_tenant_context(self, tenant):
        if tenant is None:
            raise TenantContextMissing()
        return tenant