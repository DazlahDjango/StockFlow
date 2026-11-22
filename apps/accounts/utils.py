"""
Reusable utility functions for the accounts application.
"""

import secrets
import string

from django.utils.crypto import get_random_string


# ==================================================
# EMAIL UTILITIES
# ==================================================

def normalize_email(email: str) -> str:
    """
    Normalize an email address for consistent storage
    and comparison.

    This implementation treats email addresses as
    case-insensitive, which is common in account systems.
    """

    if not isinstance(email, str):
        return ""

    return email.strip().casefold()


# ==================================================
# USERNAME UTILITIES
# ==================================================

def normalize_username(username: str) -> str:
    """
    Normalize a username by removing surrounding
    whitespace and applying case normalization.

    Whether usernames should be case-sensitive must
    remain consistent with the User model's design.
    """

    if not isinstance(username, str):
        return ""

    return username.strip().casefold()


# ==================================================
# SECURE TOKEN GENERATION
# ==================================================

def generate_secure_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure URL-safe token.

    Args:
        length: Number of random bytes used.

    Returns:
        A URL-safe random token.
    """

    if length < 16:
        raise ValueError(
            "Token length must be at least 16 bytes."
        )

    return secrets.token_urlsafe(length)


# ==================================================
# OTP GENERATION
# ==================================================

def generate_otp(length: int = 6) -> str:
    """
    Generate a cryptographically secure numeric OTP.

    Leading zeros are preserved.

    Example:
        004821
    """

    if not 4 <= length <= 10:
        raise ValueError(
            "OTP length must be between 4 and 10 digits."
        )

    return "".join(
        secrets.choice(string.digits)
        for _ in range(length)
    )


# ==================================================
# RANDOM IDENTIFIER GENERATION
# ==================================================

def generate_random_identifier(length: int = 12) -> str:
    """
    Generate a random alphanumeric identifier.

    Useful for non-secret reference identifiers.
    """

    if length < 8:
        raise ValueError(
            "Identifier length must be at least 8."
        )

    return get_random_string(
        length=length,
        allowed_chars=string.ascii_uppercase + string.digits,
    )


# ==================================================
# REQUEST UTILITIES
# ==================================================

def get_client_ip(request) -> str | None:
    """
    Retrieve the direct client IP address from the request.

    REMOTE_ADDR is used intentionally. Forwarded headers
    should only be trusted when configured through a
    trusted reverse proxy.
    """

    if request is None:
        return None

    return request.META.get("REMOTE_ADDR")