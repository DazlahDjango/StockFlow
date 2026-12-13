import pytest
from unittest.mock import patch

pytestmark = pytest.mark.django_db


class TestRegister:
    def test_register_success(self, client):
        with patch("apps.accounts.tasks.email.verification.send_verification_email.apply"):
            res = client.post(
                "/api/auth/register/",
                {
                    "email": "newuser@test.local",
                    "username": "newuser",
                    "password": "StrongPass!123",
                },
                content_type="application/json",
            )
        assert res.status_code == 201
        body = res.json()
        assert body["success"] is True
        assert body["data"]["requires_email_verification"] is True

    def test_register_duplicate_email(self, client):
        from apps.accounts.tests.factories import UserFactory
        existing = UserFactory(email="dup@test.local")
        res = client.post(
            "/api/auth/register/",
            {"email": existing.email, "username": "new", "password": "StrongPass!123"},
            content_type="application/json",
        )
        assert res.status_code == 409
        assert res.json()["error"]["code"] == "email_already_exists"

    def test_register_weak_password(self, client):
        res = client.post(
            "/api/auth/register/",
            {"email": "weak@test.local", "username": "weakuser", "password": "short"},
            content_type="application/json",
        )
        assert res.status_code == 400


class TestActivateUser:
    def test_admin_can_activate_user(self, authenticated_tenant_client, tenant):
        from apps.accounts.tests.factories import UserFactory
        from apps.tenants.models import TenantMembership
        target = UserFactory(status="inactive", is_active=False)
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=target,
            role="member",
            status="active",
            is_active=True,
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/users/{target.id}/activate/",
            content_type="application/json",
        )
        assert res.status_code == 200
        target.refresh_from_db()
        assert target.is_active is True

    def test_activate_requires_admin(self, authenticated_tenant_client, tenant):
        from apps.accounts.tests.factories import UserFactory
        from apps.tenants.models import TenantMembership
        target = UserFactory()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=target,
            role="member",
            status="active",
            is_active=True,
        )
        # Authenticated user is admin in default fixture — swap to non-admin
        from apps.accounts.tests.factories import UserFactory as UF
        non_admin = UF(status="active", is_email_verified=True)
        non_admin.set_password("StrongPass!123")
        non_admin.save()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=non_admin,
            role="member",
            status="active",
            is_active=True,
        )
        login = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/auth/login/",
            {"email": non_admin.email, "password": "StrongPass!123"},
            content_type="application/json",
        )
        token = login.json()["data"]["tokens"]["access"]
        authenticated_tenant_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/users/{target.id}/activate/",
            content_type="application/json",
        )
        assert res.status_code == 403


class TestDeactivateUser:
    def test_admin_can_deactivate_user(self, authenticated_tenant_client, tenant):
        from apps.accounts.tests.factories import UserFactory
        from apps.tenants.models import TenantMembership
        target = UserFactory(status="active", is_email_verified=True)
        target.set_password("StrongPass!123")
        target.save()
        TenantMembership.objects.create_membership(
            tenant=tenant,
            user=target,
            role="member",
            status="active",
            is_active=True,
        )
        res = authenticated_tenant_client.post(
            f"/api/t/{tenant.slug}/accounts/users/{target.id}/deactivate/",
            content_type="application/json",
        )
        assert res.status_code == 200
        target.refresh_from_db()
        assert target.is_active is False