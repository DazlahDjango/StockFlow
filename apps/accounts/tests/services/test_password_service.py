import pytest
from django.utils import timezone

from apps.accounts.constants import PASSWORD_HISTORY_COUNT, PasswordResetStatus
from apps.accounts.exceptions import (
    CurrentPasswordIncorrectError,
    InvalidPasswordResetTokenError,
    PasswordReusedError,
    PasswordTooWeakError,
    PasswordResetExpiredError,
)
from apps.accounts.models import PasswordHistory, PasswordReset
from apps.accounts.services.auth.password import PasswordService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestChangePassword:
    def test_change_password_success(self, tenant):
        user = UserFactory(password="OldPass!1234")
        PasswordService.change_password(
            user=user, current_password="OldPass!1234", new_password="NewPass!5678", tenant=tenant,
        )
        user.refresh_from_db()
        assert user.check_password("NewPass!5678") is True
        assert PasswordHistory.objects.by_user(user).count() == 1

    def test_change_password_with_wrong_current_raises(self, tenant):
        user = UserFactory(password="OldPass!1234")
        with pytest.raises(CurrentPasswordIncorrectError):
            PasswordService.change_password(
                user=user, current_password="Wrong", new_password="NewPass!5678", tenant=tenant,
            )

    def test_change_password_rejects_weak(self, tenant):
        user = UserFactory(password="OldPass!1234")
        with pytest.raises(PasswordTooWeakError):
            PasswordService.change_password(
                user=user, current_password="OldPass!1234", new_password="weak", tenant=tenant,
            )


class TestPasswordReuse:
    def test_cannot_reuse_recent_password(self, tenant):
        user = UserFactory(password="OldPass!1234")
        PasswordService.change_password(user=user, current_password="OldPass!1234", new_password="NewPass!5678", tenant=tenant)
        with pytest.raises(PasswordReusedError):
            PasswordService.change_password(
                user=user, current_password="NewPass!5678", new_password="OldPass!1234", tenant=tenant,
            )


class TestResetFlow:
    def test_request_reset_creates_token(self):
        user = UserFactory()
        result = PasswordService.request_reset(email=user.email)
        assert result["requested"] is True
        assert result["token"]
        assert PasswordReset.objects.by_user(user).pending().exists()

    def test_request_reset_for_unknown_email_returns_success(self):
        result = PasswordService.request_reset(email="ghost@x.com")
        assert result["requested"] is True
        assert "token" not in result

    def test_confirm_reset_with_valid_token(self):
        user = UserFactory(password="OldPass!1234")
        request = PasswordService.request_reset(email=user.email)
        result = PasswordService.confirm_reset(token=request["token"], new_password="BrandNew!9876")
        assert result["reset"] is True
        user.refresh_from_db()
        assert user.check_password("BrandNew!9876") is True

    def test_confirm_reset_with_invalid_token_raises(self):
        with pytest.raises(InvalidPasswordResetTokenError):
            PasswordService.confirm_reset(token="garbage", new_password="BrandNew!9876")

    def test_confirm_reset_with_expired_token_raises(self):
        user = UserFactory()
        request = PasswordService.request_reset(email=user.email)
        reset = PasswordReset.objects.by_user(user).pending().newest_first().first()
        reset.expires_at = timezone.now() - timezone.timedelta(hours=1)
        reset.save()
        with pytest.raises(PasswordResetExpiredError):
            PasswordService.confirm_reset(token=request["token"], new_password="BrandNew!9876")


class TestSetPassword:
    def test_set_password_skips_current_check(self):
        user = UserFactory(password="OldPass!1234")
        PasswordService.set_password(user=user, new_password="AdminSet!9999", reason="admin_reset")
        user.refresh_from_db()
        assert user.check_password("AdminSet!9999") is True