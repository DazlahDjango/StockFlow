import pytest
from django.core.exceptions import ValidationError

from apps.accounts.validators import (
    validate_username,
    validate_email,
    validate_phone_number,
    validate_password_strength,
    validate_slug,
    validate_safe_url,
    validate_no_null_bytes,
    validate_timezone,
    validate_currency,
)


class TestUsernameValidator:
    def test_valid_usernames(self):
        assert validate_username("testuser") == "testuser"
        assert validate_username("test_user") == "test_user"
        assert validate_username("test123") == "test123"

    def test_invalid_usernames(self):
        with pytest.raises(ValidationError):
            validate_username("ab")  # Too short
        with pytest.raises(ValidationError):
            validate_username("a" * 40)  # Too long
        with pytest.raises(ValidationError):
            validate_username("test-user")  # Hyphens not allowed
        with pytest.raises(ValidationError):
            validate_username("test user")  # Spaces not allowed
        with pytest.raises(ValidationError):
            validate_username("admin")  # Reserved


class TestEmailValidator:
    def test_valid_emails(self):
        assert validate_email("test@example.com") == "test@example.com"
        assert validate_email("TEST@EXAMPLE.COM") == "test@example.com"  # Lowercased

    def test_invalid_emails(self):
        with pytest.raises(ValidationError):
            validate_email("not-an-email")
        with pytest.raises(ValidationError):
            validate_email("test@")


class TestPasswordValidator:
    def test_valid_passwords(self):
        # Must be 12+ chars, upper, lower, number, special
        assert validate_password_strength("StrongPass!123") is not None
        assert validate_password_strength("Another$Good1Pass") is not None

    def test_invalid_passwords(self):
        with pytest.raises(ValidationError):
            validate_password_strength("short")  # Too short
        with pytest.raises(ValidationError):
            validate_password_strength("alllowercase123!")  # No uppercase
        with pytest.raises(ValidationError):
            validate_password_strength("ALLUPPERCASE123!")  # No lowercase
        with pytest.raises(ValidationError):
            validate_password_strength("NoNumbersHere!")  # No number
        with pytest.raises(ValidationError):
            validate_password_strength("NoSpecialChar123")  # No special
        with pytest.raises(ValidationError):
            validate_password_strength("Has Space 123!")  # Whitespace


class TestMiscValidators:
    def test_phone_number(self):
        assert validate_phone_number("+254712345678") == "+254712345678"
        with pytest.raises(ValidationError):
            validate_phone_number("invalid")

    def test_slug(self):
        assert validate_slug("valid-slug-123") == "valid-slug-123"
        with pytest.raises(ValidationError):
            validate_slug("Invalid Slug")

    def test_timezone(self):
        assert validate_timezone("Africa/Nairobi") == "Africa/Nairobi"
        with pytest.raises(ValidationError):
            validate_timezone("Not/A/Timezone")

    def test_currency(self):
        assert validate_currency("KES") == "KES"
        with pytest.raises(ValidationError):
            validate_currency("kes")

    def test_safe_url(self):
        assert validate_safe_url("https://stockflow.app") == "https://stockflow.app"
        with pytest.raises(ValidationError):
            validate_safe_url("javascript:alert(1)")

    def test_no_null_bytes(self):
        assert validate_no_null_bytes("hello") == "hello"
        with pytest.raises(ValidationError):
            validate_no_null_bytes("hello\x00world")