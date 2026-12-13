import pytest

from apps.accounts.models import PasswordReset
from apps.accounts.tests.factories import UserFactory
from apps.accounts.services.auth.password import PasswordService

pytestmark = pytest.mark.django_db


class TestPasswordResetEndToEnd:
    def test_request_and_confirm_reset(self, user):
        user.set_password("OldPass!1234")
        user.save()

        # 1. Request
        request = PasswordService.request_reset(email=user.email)
        assert request["token"]

        # 2. Confirm
        result = PasswordService.confirm_reset(
            token=request["token"], new_password="BrandNew!9876",
        )
        assert result["reset"] is True

        # 3. Login works with new password
        user.refresh_from_db()
        assert user.check_password("BrandNew!9876") is True

        # 4. Reset token is consumed
        reset = PasswordReset.objects.by_user(user).newest_first().first()
        assert reset.status == "used"