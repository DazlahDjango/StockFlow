import pyotp
import pytest

from apps.accounts.services.auth.mfa import MFAService

pytestmark = pytest.mark.django_db


class TestMFAEnroll:
    def test_enroll_returns_secret(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/enroll/",
            {"name": "Test"},
            content_type="application/json",
        )
        assert res.status_code == 201
        body = res.json()["data"]
        assert body["secret"]
        assert body["provisioning_uri"]


class TestMFAConfirm:
    def test_confirm_enables_mfa(self, authenticated_tenant_client, tenant, active_tenant_user):
        enroll = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/enroll/",
            {}, content_type="application/json",
        ).json()["data"]
        code = pyotp.TOTP(enroll["secret"]).now()
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/confirm/",
            {"device_id": enroll["device_id"], "code": code},
            content_type="application/json",
        )
        assert res.status_code == 200
        assert len(res.json()["data"]["backup_codes"]) == 10
        active_tenant_user.refresh_from_db()
        assert active_tenant_user.is_mfa_enabled is True


class TestMFADisable:
    def test_disable_requires_password(self, authenticated_tenant_client, tenant, active_tenant_user):
        enroll = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/enroll/",
            {}, content_type="application/json",
        ).json()["data"]
        code = pyotp.TOTP(enroll["secret"]).now()
        authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/confirm/",
            {"device_id": enroll["device_id"], "code": code},
            content_type="application/json",
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/disable/",
            {"password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 200


class TestMFARegenerateBackupCodes:
    def test_regenerate_returns_codes(self, authenticated_tenant_client, tenant):
        enroll = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/enroll/",
            {}, content_type="application/json",
        ).json()["data"]
        code = pyotp.TOTP(enroll["secret"]).now()
        authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/confirm/",
            {"device_id": enroll["device_id"], "code": code},
            content_type="application/json",
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/backup-codes/regenerate/",
            {}, content_type="application/json",
        )
        assert res.status_code == 200
        assert len(res.json()["data"]["backup_codes"]) == 10


class TestMFADeviceViewSet:
    def test_list_devices(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.get(
            f"/api/t/{tenant.slug}/accounts/mfa/devices/",
        )
        assert res.status_code == 200
        assert isinstance(res.json()["data"], list)

    def test_delete_device(self, authenticated_tenant_client, tenant):
        enroll = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/enroll/",
            {}, content_type="application/json",
        ).json()["data"]
        res = authenticated_tenant_client.delete(
            f"/api/t/{tenant.slug}/accounts/mfa/devices/{enroll['device_id']}/",
        )
        assert res.status_code == 200


class TestTenantMFALoginVerify:
    def test_mfa_login_flow(self, client, tenant, active_tenant_user):
        enroll = MFAService.enroll_totp(user=active_tenant_user, tenant=tenant)
        MFAService.confirm_totp(
            user=active_tenant_user, tenant=tenant,
            device_id=enroll["device_id"],
            code=pyotp.TOTP(enroll["secret"]).now(),
        )
        login = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": active_tenant_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert login.json()["data"]["mfa_required"] is True
        verify = client.post(
            f"/api/t/{tenant.slug}/accounts/auth/mfa/verify/",
            {
                "mfa_token": login.json()["data"]["mfa_token"],
                "code": pyotp.TOTP(enroll["secret"]).now(),
            },
            content_type="application/json",
        )
        assert verify.status_code == 200
        assert verify.json()["data"]["tokens"]["access"]