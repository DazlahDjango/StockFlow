import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models, transaction
from django.utils import timezone

from apps.accounts.constants import Gender, UserStatus, UserType
from apps.accounts.managers.user import UserManager, AllObjectsUserManager
from apps.accounts.validators import validate_email, validate_phone_number, validate_username
from apps.common.models.soft_delete import SoftDeleteModel
from apps.common.models.timestamped import TimeStampedModel


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel, SoftDeleteModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True, validators=[validate_email])
    username = models.CharField(max_length=32, unique=True, db_index=True, validators=[validate_username])
    first_name = models.CharField(max_length=64, blank=True, default="")
    last_name = models.CharField(max_length=64, blank=True, default="")
    phone_number = models.CharField(max_length=20, blank=True, default="", validators=[validate_phone_number])
    gender = models.CharField(max_length=16, choices=Gender.choices, blank=True, default="")
    date_of_birth = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to="accounts/avatars/%Y/%m/", null=True, blank=True)
    user_type = models.CharField(max_length=16, choices=UserType.choices, default=UserType.TENANT, db_index=True)
    status = models.CharField(max_length=16, choices=UserStatus.choices, default=UserStatus.PENDING, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False, db_index=True)
    is_phone_verified = models.BooleanField(default=False)
    is_mfa_enabled = models.BooleanField(default=False, db_index=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_login_at = models.DateTimeField(null=True, blank=True)
    last_activity_at = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(null=True, blank=True)
    failed_login_count = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True, db_index=True)
    timezone = models.CharField(max_length=64, blank=True, default="UTC")
    locale = models.CharField(max_length=16, blank=True, default="en")
    accepted_terms_at = models.DateTimeField(null=True, blank=True)
    accepted_privacy_at = models.DateTimeField(null=True, blank=True)

    objects = UserManager()
    all_objects = AllObjectsUserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        db_table = "accounts_user"
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["username"]),
            models.Index(fields=["status", "is_active"]),
            models.Index(fields=["user_type", "status"]),
            models.Index(fields=["is_email_verified", "is_active"]),
            models.Index(fields=["locked_until"]),
        ]

    def __str__(self):
        return self.email

    def get_full_name(self):
        full = f"{self.first_name} {self.last_name}".strip()
        return full or self.username or self.email

    def get_short_name(self):
        return self.first_name or self.username or self.email.split("@")[0]

    def get_display_name(self):
        return self.get_full_name()

    @property
    def is_locked(self):
        return self.locked_until is not None and self.locked_until > timezone.now()

    @property
    def is_pending(self):
        return self.status == UserStatus.PENDING

    @property
    def is_suspended(self):
        return self.status == UserStatus.SUSPENDED

    @property
    def is_archived(self):
        return self.status == UserStatus.ARCHIVED

    @property
    def can_authenticate(self):
        return self.is_active and not self.is_deleted and self.status not in (UserStatus.SUSPENDED, UserStatus.ARCHIVED, UserStatus.LOCKED)

    @property
    def is_platform_operator(self):
        return bool(self.is_superuser and self.is_staff and self.user_type == UserType.PLATFORM)

    @property
    def is_platform_superadmin(self):
        return self.is_platform_operator and self.can_authenticate

    def mark_email_verified(self):
        self.is_email_verified = True
        self.email_verified_at = timezone.now()
        self.save(update_fields=["is_email_verified", "email_verified_at", "updated_at"])

    def mark_phone_verified(self):
        self.is_phone_verified = True
        self.phone_verified_at = timezone.now()
        self.save(update_fields=["is_phone_verified", "phone_verified_at", "updated_at"])

    def record_login(self, ip=None):
        now = timezone.now()
        self.last_login_at = now
        self.last_login_ip = ip
        self.failed_login_count = 0
        self.locked_until = None
        self.save(update_fields=["last_login_at", "last_login_ip", "failed_login_count", "locked_until", "updated_at"])

    @transaction.atomic
    def record_failed_login(self, max_failures, lockout_duration_seconds):
        user = type(self).objects.select_for_update().get(pk=self.pk)
        user.failed_login_count += 1
        if user.failed_login_count >= max_failures:
            user.locked_until = timezone.now() + timezone.timedelta(seconds=lockout_duration_seconds)
            user.status = UserStatus.LOCKED
        user.save(update_fields=["failed_login_count", "locked_until", "status", "updated_at"])
        self.failed_login_count = user.failed_login_count
        self.locked_until = user.locked_until
        self.status = user.status

    def unlock(self):
        self.failed_login_count = 0
        self.locked_until = None
        if self.status == UserStatus.LOCKED:
            self.status = UserStatus.ACTIVE
        self.save(update_fields=["failed_login_count", "locked_until", "status", "updated_at"])

    def touch_activity(self):
        self.last_activity_at = timezone.now()
        self.save(update_fields=["last_activity_at", "updated_at"])