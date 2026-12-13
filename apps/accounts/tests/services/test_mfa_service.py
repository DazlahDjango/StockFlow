import pyotp
import pytest

from apps.accounts.exceptions import (
    MFAAlreadyEnabledError,
    MFADeviceNotFoundError,
    MFAInvalidError,
    MFANotEnabledError,
    TenantContextMissingError,
)
from apps.accounts.models import MFADevice
from apps.accounts.services.auth.mfa import MFAService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestEnrollTotp:
    def test_tenantless_enrollment_requires_platform_superadmin(self):
        user = UserFactory()
        with pytest.raises(TenantContextMissingError):
            MFAService.enroll_totp(user=user, tenant=None)

    def test_enroll_creates_unconfirmed_device(self, tenant):
        user = UserFactory()
        result = MFAService.enroll_totp(user=user, tenant=tenant, name="Test")
        assert result["secret"]
        assert result["provisioning_uri"]
        device = MFADevice.objects.get(pk=result["device_id"])
        assert device.is_confirmed is False
        assert device.is_primary is True

    def test_enroll_fails_if_mfa_already_enabled(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        code = pyotp.TOTP(enroll["secret"]).now()
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=code)
        with pytest.raises(MFAAlreadyEnabledError):
            MFAService.enroll_totp(user=user, tenant=tenant)


class TestConfirmTotp:
    def test_confirm_with_valid_code_enables_mfa(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        code = pyotp.TOTP(enroll["secret"]).now()
        result = MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=code)
        assert result["device_id"]
        assert len(result["backup_codes"]) == 10
        user.refresh_from_db()
        assert user.is_mfa_enabled is True

    def test_confirm_with_invalid_code_raises(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        with pytest.raises(MFAInvalidError):
            MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code="000000")

    def test_confirm_unknown_device_raises(self, tenant):
        user = UserFactory()
        with pytest.raises(MFADeviceNotFoundError):
            MFAService.confirm_totp(user=user, tenant=tenant, device_id="00000000-0000-0000-0000-000000000000", code="000000")


class TestVerifyCode:
    def test_verify_code_with_valid_totp(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=pyotp.TOTP(enroll["secret"]).now())
        user.refresh_from_db()
        assert MFAService.verify_code(user=user, tenant=tenant, code=pyotp.TOTP(enroll["secret"]).now()) is True

    def test_verify_code_with_backup_code_consumes_it(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        codes = MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=pyotp.TOTP(enroll["secret"]).now())["backup_codes"]
        user.refresh_from_db()
        assert MFAService.verify_code(user=user, tenant=tenant, code=codes[0]) is True
        # Second use should fail
        assert MFAService.verify_code(user=user, tenant=tenant, code=codes[0]) is False


class TestDisable:
    def test_disable_deactivates_all_devices_and_user_flag(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=pyotp.TOTP(enroll["secret"]).now())
        result = MFAService.disable(user=user, tenant=tenant)
        assert result["disabled"] is True
        user.refresh_from_db()
        assert user.is_mfa_enabled is False

    def test_disable_when_not_enabled_raises(self, tenant):
        user = UserFactory()
        with pytest.raises(MFANotEnabledError):
            MFAService.disable(user=user, tenant=tenant)


class TestRegenerateBackupCodes:
    def test_regenerate_returns_new_codes(self, tenant):
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=pyotp.TOTP(enroll["secret"]).now())
        result = MFAService.regenerate_backup_codes(user=user, tenant=tenant)
        assert len(result["backup_codes"]) == 10