import pytest
from apps.accounts.constants import UserStatus
from apps.accounts.exceptions import (
    EmailAlreadyExistsError,
    PasswordTooWeakError,
    UsernameAlreadyExistsError,
)
from apps.accounts.services.registration.user_registration import UserRegistrationService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestRegister:
    def test_register_creates_pending_user(self):
        result = UserRegistrationService.register(
            email="new@example.com",
            username="newuser",
            password="StrongPass!123",
        )
        assert result["requires_email_verification"] is True
        user = result["user"]
        assert user.status == UserStatus.PENDING
        assert user.is_email_verified is False

    def test_register_duplicate_email_raises(self):
        UserFactory(email="existing@example.com")
        with pytest.raises(EmailAlreadyExistsError):
            UserRegistrationService.register(
                email="existing@example.com", username="newuser", password="StrongPass!123",
            )

    def test_register_duplicate_username_raises(self):
        UserFactory(username="taken")
        with pytest.raises(UsernameAlreadyExistsError):
            UserRegistrationService.register(
                email="new@example.com", username="taken", password="StrongPass!123",
            )

    def test_register_rejects_weak_password(self):
        with pytest.raises(PasswordTooWeakError):
            UserRegistrationService.register(
                email="new@example.com", username="newuser", password="weak",
            )


class TestResendVerification:
    def test_resend_for_unknown_email_returns_sent_false(self):
        result = UserRegistrationService.resend_verification(email="ghost@x.com")
        assert result["sent"] is False

    def test_resend_for_already_verified_returns_sent_false(self):
        user = UserFactory(is_email_verified=True)
        result = UserRegistrationService.resend_verification(email=user.email)
        assert result["sent"] is False