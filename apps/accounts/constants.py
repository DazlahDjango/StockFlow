from django.db import models


class UserStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    INACTIVE = "inactive", "Inactive"
    SUSPENDED = "suspended", "Suspended"
    LOCKED = "locked", "Locked"
    ARCHIVED = "archived", "Archived"


class UserType(models.TextChoices):
    PLATFORM = "platform", "Platform"
    TENANT = "tenant", "Tenant"
    SYSTEM = "system", "System"


class TokenScope(models.TextChoices):
    PLATFORM = "platform", "Platform"
    TENANT = "tenant", "Tenant"


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    OTHER = "other", "Other"
    UNDISCLOSED = "undisclosed", "Undisclosed"


class MFAType(models.TextChoices):
    TOTP = "totp", "TOTP"
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    BACKUP_CODES = "backup_codes", "Backup Codes"


class MFAStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    DISABLED = "disabled", "Disabled"
    REVOKED = "revoked", "Revoked"


class SessionStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"
    LOGGED_OUT = "logged_out", "Logged Out"


class SessionRevokeReason(models.TextChoices):
    USER_LOGOUT = "user_logout", "User Logout"
    USER_REVOKED = "user_revoked", "User Revoked"
    PASSWORD_CHANGED = "password_changed", "Password Changed"
    MFA_CHANGED = "mfa_changed", "MFA Changed"
    ADMIN_REVOKED = "admin_revoked", "Admin Revoked"
    SECURITY_EVENT = "security_event", "Security Event"
    EXPIRED = "expired", "Expired"


class LoginAttemptResult(models.TextChoices):
    SUCCESS = "success", "Success"
    INVALID_CREDENTIALS = "invalid_credentials", "Invalid Credentials"
    INVALID_MFA = "invalid_mfa", "Invalid MFA"
    LOCKED = "locked", "Locked"
    INACTIVE = "inactive", "Inactive"
    SUSPENDED = "suspended", "Suspended"
    UNVERIFIED = "unverified", "Unverified"
    THROTTLED = "throttled", "Throttled"


class VerificationStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    VERIFIED = "verified", "Verified"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"


class PasswordResetStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    USED = "used", "Used"
    EXPIRED = "expired", "Expired"
    REVOKED = "revoked", "Revoked"


class APIKeyStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    REVOKED = "revoked", "Revoked"
    EXPIRED = "expired", "Expired"


class APIKeyScope(models.TextChoices):
    READ = "read", "Read"
    WRITE = "write", "Write"
    ADMIN = "admin", "Admin"


class NotificationChannel(models.TextChoices):
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    PUSH = "push", "Push"
    IN_APP = "in_app", "In App"


class NotificationCategory(models.TextChoices):
    SECURITY = "security", "Security"
    ACCOUNT = "account", "Account"
    OPERATIONS = "operations", "Operations"
    MARKETING = "marketing", "Marketing"


class SSOProvider(models.TextChoices):
    GOOGLE = "google", "Google"
    MICROSOFT = "microsoft", "Microsoft"
    GITHUB = "github", "GitHub"
    SAML = "saml", "SAML"
    LDAP = "ldap", "LDAP"


USER_STATUS_CHOICES = UserStatus.choices
USER_TYPE_CHOICES = UserType.choices
GENDER_CHOICES = Gender.choices
MFA_TYPE_CHOICES = MFAType.choices
MFA_STATUS_CHOICES = MFAStatus.choices
SESSION_STATUS_CHOICES = SessionStatus.choices
SESSION_REVOKE_REASON_CHOICES = SessionRevokeReason.choices
LOGIN_ATTEMPT_RESULT_CHOICES = LoginAttemptResult.choices
VERIFICATION_STATUS_CHOICES = VerificationStatus.choices
PASSWORD_RESET_STATUS_CHOICES = PasswordResetStatus.choices
API_KEY_STATUS_CHOICES = APIKeyStatus.choices
API_KEY_SCOPE_CHOICES = APIKeyScope.choices
NOTIFICATION_CHANNEL_CHOICES = NotificationChannel.choices
NOTIFICATION_CATEGORY_CHOICES = NotificationCategory.choices
SSO_PROVIDER_CHOICES = SSOProvider.choices

USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 32
USERNAME_PATTERN = r"^[a-zA-Z0-9_]+$"

PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
PASSWORD_HISTORY_COUNT = 5
PASSWORD_RESET_TOKEN_MAX_AGE = 60 * 60
PASSWORD_RESET_MAX_ATTEMPTS = 5

EMAIL_VERIFICATION_TOKEN_MAX_AGE = 60 * 60 * 24
EMAIL_VERIFICATION_MAX_ATTEMPTS = 5
EMAIL_VERIFICATION_RESEND_COOLDOWN = 60

MFA_TOTP_ISSUER = "StockFlow"
MFA_BACKUP_CODE_COUNT = 10
MFA_BACKUP_CODE_LENGTH = 10
MFA_SESSION_VALIDITY = 60 * 60 * 12

LOGIN_ATTEMPT_MAX_FAILURES = 5
LOGIN_ATTEMPT_LOCKOUT_WINDOW = 60 * 15
LOGIN_ATTEMPT_LOCKOUT_DURATION = 60 * 30
LOGIN_ATTEMPT_RETENTION_DAYS = 90
LOGIN_ATTEMPT_THROTTLE_RATE = "10/minute"

SESSION_IDLE_TIMEOUT = 60 * 30
SESSION_ABSOLUTE_TIMEOUT = 60 * 60 * 24 * 7
SESSION_RETENTION_DAYS = 30

API_KEY_MAX_ACTIVE_PER_USER = 5
API_KEY_PREFIX_LENGTH = 8
API_KEY_RETENTION_DAYS = 90

AUDIT_RETENTION_DAYS = 365

AVATAR_MAX_SIZE_BYTES = 2 * 1024 * 1024
AVATAR_ALLOWED_EXTENSIONS = ("jpg", "jpeg", "png", "webp")
AVATAR_ALLOWED_MIME_TYPES = ("image/jpeg", "image/png", "image/webp")
AVATAR_MAX_DIMENSION = 2048
AVATAR_OUTPUT_DIMENSION = 512

DISPLAY_NAME_MAX_LENGTH = 64
BIO_MAX_LENGTH = 500
PHONE_NUMBER_MAX_LENGTH = 20
JOB_TITLE_MAX_LENGTH = 100
DEPARTMENT_MAX_LENGTH = 100
TIMEZONE_MAX_LENGTH = 64
LOCALE_MAX_LENGTH = 16
CURRENCY_MAX_LENGTH = 8

PERMISSION_CACHE_TTL = 60 * 5
SESSION_CACHE_TTL = 60 * 30
USER_CACHE_TTL = 60 * 5