import pytest
from unittest.mock import patch

from apps.accounts.models import PasswordReset
from apps.accounts.services.auth.password import PasswordService
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus

pytestmark = pytest.mark.django_db


class TestPasswordChange:
    def test_change_success(self, authenticated_tenant_client, tenant, active_tenant_user):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/password/change/",
            {
                "current_password": "StrongPass!123",
                "new_password": "BrandNew!9876",
                "confirm_password": "BrandNew!9876",
            },
            content_type="application/json",
        )
        assert res.status_code == 200
        active_tenant_user.refresh_from_db()
        assert active_tenant_user.check_password("BrandNew!9876")

    def test_change_wrong_current(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/password/change/",
            {
                "current_password": "wrong",
                "new_password": "BrandNew!9876",
                "confirm_password": "BrandNew!9876",
            },
            content_type="application/json",
        )
        assert res.status_code == 400
        assert res.json()["error"]["code"] == "current_password_incorrect"

    def test_change_mismatch_confirm(self, authenticated_tenant_client, tenant):
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/password/change/",
            {
                "current_password": "StrongPass!123",
                "new_password": "BrandNew!9876",
                "confirm_password": "Different!0000",
            },
            content_type="application/json",
        )
        assert res.status_code == 400


class TestPasswordResetRequest:
    def test_request_returns_success(self, client):
        user = UserFactory()
        with (
            patch("apps.accounts.api.throttles.PasswordResetRequestThrottle.allow_request", return_value=True),
            patch("apps.accounts.tasks.email.password_reset.send_password_reset_email.apply"),
        ):
            res = client.post(
                "/api/auth/password/reset/",
                {"email": user.email},
                content_type="application/json",
            )
        assert res.status_code == 200
        assert res.json()["data"]["requested"] is True

    def test_request_unknown_email_returns_success_antienumeration(self, client):
        with patch("apps.accounts.api.throttles.PasswordResetRequestThrottle.allow_request", return_value=True):
            res = client.post(
                "/api/auth/password/reset/",
                {"email": "ghost@test.local"},
                content_type="application/json",
            )
        assert res.status_code == 200
        assert res.json()["data"]["requested"] is True


class TestPasswordResetConfirm:
    def test_confirm_success(self, client):
        user = UserFactory()
        user.set_password("OldPass!1234")
        user.save()
        request = PasswordService.request_reset(email=user.email)
        with (
            patch("apps.accounts.api.throttles.PasswordResetConfirmThrottle.allow_request", return_value=True),
            patch("apps.accounts.tasks.email.password_reset.send_password_reset_email.apply"),
        ):
            res = client.post(
                "/api/auth/password/reset/confirm/",
                {"token": request["token"], "new_password": "BrandNew!9876", "confirm_password": "BrandNew!9876"},
                content_type="application/json",
            )
        assert res.status_code == 200
        user.refresh_from_db()
        assert user.check_password("BrandNew!9876")

    def test_confirm_invalid_token(self, client):
        with patch("apps.accounts.api.throttles.PasswordResetConfirmThrottle.allow_request", return_value=True):
            res = client.post(
                "/api/auth/password/reset/confirm/",
                {"token": "garbage", "new_password": "BrandNew!9876", "confirm_password": "BrandNew!9876"},
                content_type="application/json",
            )
        assert res.status_code == 400


class TestAdminPasswordReset:
    def test_admin_can_reset_user_password(self, authenticated_tenant_client, tenant):
        from apps.tenants.models import TenantMembership
        target = UserFactory()
        target.set_password("OldPass!1234")
        target.save()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=target,
            role=UserRole.WAREHOUSE_STAFF,
            status=MembershipStatus.ACTIVE,
            is_active=True,
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/users/{target.id}/password/reset/",
            {"new_password": "Forced!New9876"},
            content_type="application/json",
        )
        assert res.status_code == 200
        target.refresh_from_db()
        assert target.check_password("Forced!New9876")