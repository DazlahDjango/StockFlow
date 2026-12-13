import pytest
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.constants import TokenScope, UserStatus
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def disable_login_throttles_for_isolation_tests(monkeypatch):
    from apps.accounts.api.throttles import LoginIpThrottle, LoginThrottle

    for throttle in (LoginIpThrottle, LoginThrottle):
        monkeypatch.setattr(throttle, "allow_request", lambda self, request, view: True)


class TestTokenIsolation:
    def test_tenant_token_rejected_for_different_tenant(self, client, two_tenants, owner_user):
        tenant_a, tenant_b = two_tenants
        owner_user.status = UserStatus.ACTIVE
        owner_user.is_active = True
        owner_user.is_email_verified = True
        owner_user.set_password("StrongPass!123")
        owner_user.save()
        TenantMembership.objects.create_membership(
            tenant=tenant_a,
            user=owner_user,
            role=UserRole.WAREHOUSE_STAFF,
            status=MembershipStatus.ACTIVE,
            is_active=True,
        )

        # Login to tenant A
        login = client.post(
            f"/api/t/{tenant_a.slug}/accounts/auth/login/",
            {"email": owner_user.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        token = login.json()["data"]["tokens"]["access"]

        # Try to use it on tenant B
        response = client.get(
            f"/api/t/{tenant_b.slug}/accounts/me/",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )
        assert response.status_code in (401, 403)

    def test_platform_superadmin_can_access_tenant_context(self, client, tenant):
        from apps.accounts.models import User
        User.objects.create_platform_superadmin(
            email="platform@test.local",
            username="platform",
            password="StrongPass!123",
        )
        login = client.post(
            "/api/auth/login/",
            {"email": "platform@test.local", "password": "StrongPass!123"},
            content_type="application/json",
        )
        token = login.json()["data"]["tokens"]["access"]
        access = AccessToken(token)
        assert access["scope"] == TokenScope.PLATFORM

        response = client.get(
            f"/api/t/{tenant.slug}/accounts/me/",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )
        assert response.status_code == 200