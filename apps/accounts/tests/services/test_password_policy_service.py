import pytest
from apps.accounts.constants import PASSWORD_HISTORY_COUNT
from apps.accounts.exceptions import PasswordReusedError, PasswordTooWeakError
from apps.accounts.services.auth.password import PasswordService
from apps.accounts.services.security.password_policy import PasswordPolicyService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestStrength:
    def test_rejects_short(self):
        with pytest.raises(PasswordTooWeakError):
            PasswordPolicyService.evaluate_strength(password="short")

    def test_accepts_strong(self):
        assert PasswordPolicyService.evaluate_strength(password="StrongPass!123")["ok"] is True


class TestReuse:
    def test_rejects_recent_password(self):
        user = UserFactory(password="Original!1234")
        PasswordService.change_password(user=user, current_password="Original!1234", new_password="Changed!5678")
        with pytest.raises(PasswordReusedError):
            PasswordPolicyService.evaluate_reuse(user=user, new_password="Original!1234")

    def test_allows_new_password(self):
        user = UserFactory(password="Original!1234")
        assert PasswordPolicyService.evaluate_reuse(user=user, new_password="BrandNew!9999")["ok"] is True