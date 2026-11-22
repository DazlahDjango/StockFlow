"""
Custom validators for the accounts application.
"""

import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import (
    EmailValidator,
    MaxLengthValidator,
    MinLengthValidator,
    RegexValidator,
)
from django.contrib.auth.password_validation import validate_password

from .constants import (
    EMAIL_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    PHONE_NUMBER_MAX_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
)


# ==================================================
# REGULAR EXPRESSIONS
# ==================================================

USERNAME_REGEX = r"^[\w.@+-]+\Z"

PHONE_NUMBER_REGEX = r"^\+[1-9]\d{1,14}$"


# ==================================================
# USERNAME VALIDATION
# ==================================================

def validate_username(value: str) -> None:
    """
    Validate a username.

    Allowed characters:
    - Letters
    - Numbers
    - Underscores
    - Periods
    - @ symbols
    - Plus signs
    - Hyphens
    """

    if not isinstance(value, str):
        raise ValidationError("Username must be a string.")

    value = value.strip()

    if not value:
        raise ValidationError("Username cannot be empty.")

    MinLengthValidator(USERNAME_MIN_LENGTH)(value)
    MaxLengthValidator(USERNAME_MAX_LENGTH)(value)

    RegexValidator(
        regex=USERNAME_REGEX,
        message=(
            "Username contains invalid characters. "
            "Use letters, numbers, underscores, periods, "
            "@ symbols, plus signs or hyphens."
        ),
        code="invalid_username",
    )(value)


# ==================================================
# EMAIL VALIDATION
# ==================================================

def validate_account_email(value: str) -> None:
    """
    Validate an account email address.
    """

    if not isinstance(value, str):
        raise ValidationError("Email must be a string.")

    value = value.strip()

    if not value:
        raise ValidationError("Email address cannot be empty.")

    MaxLengthValidator(EMAIL_MAX_LENGTH)(value)
    EmailValidator()(value)


# ==================================================
# PHONE NUMBER VALIDATION
# ==================================================

def validate_phone_number(value: str) -> None:
    """
    Validate an international phone number using E.164 format.

    Examples:
        +254712345678
        +12025550123
        +447911123456

    The country code must be included.
    """

    if not isinstance(value, str):
        raise ValidationError("Phone number must be a string.")

    value = value.strip()

    if not value:
        raise ValidationError("Phone number cannot be empty.")

    MaxLengthValidator(PHONE_NUMBER_MAX_LENGTH)(value)

    RegexValidator(
        regex=PHONE_NUMBER_REGEX,
        message=(
            "Enter a valid international phone number "
            "in E.164 format, e.g. +254712345678."
        ),
        code="invalid_phone_number",
    )(value)


# ==================================================
# PASSWORD VALIDATION
# ==================================================

def validate_account_password(
    value: str,
    user=None,
) -> None:
    """
    Validate a password using Django's configured
    password validation rules.

    This allows the configured validators in settings
    to remain the central password policy.
    """

    if not isinstance(value, str):
        raise ValidationError("Password must be a string.")

    if len(value) < PASSWORD_MIN_LENGTH:
        raise ValidationError(
            f"Password must contain at least "
            f"{PASSWORD_MIN_LENGTH} characters.",
            code="password_too_short",
        )

    validate_password(value, user=user)


# ==================================================
# GENERIC REQUIRED STRING VALIDATION
# ==================================================

def validate_non_empty_string(value: str) -> None:
    """
    Ensure that a supplied string is not empty
    or composed entirely of whitespace.
    """

    if not isinstance(value, str):
        raise ValidationError("Value must be a string.")

    if not value.strip():
        raise ValidationError(
            "This field cannot be empty.",
            code="empty_value",
        )