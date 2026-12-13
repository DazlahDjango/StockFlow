import pyotp
import pytest

from apps.accounts.exceptions import MFAAlreadyEnabledError, MFAInvalidError
from apps.accounts.services.auth.mfa import MFAService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestMFAEnrollmentFlow:
    def test_enroll_confirm_disable(self, tenant):
        user = UserFactory()

        # 1. Enroll
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        assert enroll["secret"]

        # 2. Wrong code fails
        with pytest.raises(MFAInvalidError):
            MFAService.confirm_totp(
                user=user, tenant=tenant,
                device_id=enroll["device_id"], code="000000",
            )

        # 3. Correct code succeeds
        result = MFAService.confirm_totp(
            user=user, tenant=tenant,
            device_id=enroll["device_id"],
            code=pyotp.TOTP(enroll["secret"]).now(),
        )
        assert len(result["backup_codes"]) == 10

        # 4. Cannot enroll again while enabled
        with pytest.raises(MFAAlreadyEnabledError):
            MFAService.enroll_totp(user=user, tenant=tenant)

        # 5. Disable
        disable = MFAService.disable(user=user, tenant=tenant)
        assert disable["disabled"] is True

        user.refresh_from_db()
        assert user.is_mfa_enabled is False