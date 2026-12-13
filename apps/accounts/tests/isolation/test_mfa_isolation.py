import pyotp
import pytest

from apps.accounts.exceptions import MFADeviceNotFoundError, MFAInvalidError
from apps.accounts.models import MFADevice
from apps.accounts.services.auth.mfa import MFAService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestMFATenantIsolation:
    def test_device_in_tenant_a_not_listed_in_tenant_b(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        MFAService.enroll_totp(user=user, tenant=tenant_a)

        # Not visible in tenant_b
        assert MFADevice.objects.for_tenant(tenant_b).by_user(user).count() == 0
        assert MFADevice.objects.for_tenant(tenant_a).by_user(user).count() == 1

    def test_confirm_from_wrong_tenant_fails(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant_a)

        with pytest.raises(MFADeviceNotFoundError):
            MFAService.confirm_totp(
                user=user,
                tenant=tenant_b,
                device_id=enroll["device_id"],
                code=pyotp.TOTP(enroll["secret"]).now(),
            )

    def test_verify_code_from_wrong_tenant_returns_false(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant_a)
        MFAService.confirm_totp(
            user=user, tenant=tenant_a,
            device_id=enroll["device_id"],
            code=pyotp.TOTP(enroll["secret"]).now(),
        )

        # Correct code but wrong tenant: must fail
        code = pyotp.TOTP(enroll["secret"]).now()
        assert MFAService.verify_code(user=user, tenant=tenant_b, code=code) is False
        assert MFAService.verify_code(user=user, tenant=tenant_a, code=code) is True

    def test_remove_device_from_wrong_tenant_raises(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        enroll = MFAService.enroll_totp(user=user, tenant=tenant_a)

        with pytest.raises(MFADeviceNotFoundError):
            MFAService.remove_device(
                user=user, tenant=tenant_b, device_id=enroll["device_id"],
            )

        # Device still active in tenant A
        device = MFADevice.objects.for_tenant(tenant_a).get(pk=enroll["device_id"])
        assert device.is_active is True

    def test_platform_mfa_devices_do_not_leak_to_tenants(self, two_tenants):
        """Platform-admin devices (tenant=None) must be invisible from tenant endpoints."""
        from apps.accounts.models import User
        platform_user = User.objects.create_platform_superadmin(
            email="platform@test.local",
            username="platform",
            password="StrongPass!123",
        )
        # Platform admin can enroll a tenantless MFA device
        enroll = MFAService.enroll_totp(user=platform_user, tenant=None)
        device = MFADevice.objects.get(pk=enroll["device_id"])
        assert device.tenant_id is None

        # That device must not be visible from any tenant
        tenant_a, tenant_b = two_tenants
        assert not MFADevice.objects.for_tenant(tenant_a).filter(pk=device.pk).exists()
        assert not MFADevice.objects.for_tenant(tenant_b).filter(pk=device.pk).exists()