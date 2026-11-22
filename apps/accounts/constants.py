"""
Account-related constants and predefined choices.

Keep reusable values here instead of scattering them
throughout the accounts application.
"""

from django.db import models


# ==================================================
# USERNAME
# ==================================================

USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 150

USERNAME_ALLOWED_CHARACTERS = (
    "Letters, numbers, underscores, periods, @, + and hyphens."
)


# ==================================================
# EMAIL
# ==================================================

EMAIL_MAX_LENGTH = 254


# ==================================================
# PHONE NUMBER
# ==================================================

PHONE_NUMBER_MAX_LENGTH = 16
PHONE_NUMBER_FORMAT = "E.164"


# ==================================================
# PASSWORD
# ==================================================

PASSWORD_MIN_LENGTH = 10


# ==================================================
# VERIFICATION
# ==================================================

DEFAULT_OTP_LENGTH = 6
VERIFICATION_TOKEN_BYTES = 32
OTP_EXPIRY_MINUTES = 10


# ==================================================
# ACCOUNT STATUS
# ==================================================

class AccountStatus(models.TextChoices):
    """
    Represents the lifecycle status of a user account.
    """

    PENDING = "pending", "Pending"
    ACTIVE = "active", "Active"
    SUSPENDED = "suspended", "Suspended"
    DEACTIVATED = "deactivated", "Deactivated"


# ==================================================
# ACCOUNT VERIFICATION STATUS
# ==================================================

class VerificationStatus(models.TextChoices):
    """
    Represents account verification states.
    """

    UNVERIFIED = "unverified", "Unverified"
    PENDING = "pending", "Pending Verification"
    VERIFIED = "verified", "Verified"