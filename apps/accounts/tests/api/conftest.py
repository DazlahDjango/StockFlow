"""Shared fixtures for API tests. Uses real tokens through the auth class."""
import pytest
import uuid
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.constants import UserStatus
from apps.accounts.models import Session
from apps.accounts.services.auth.jwt import JWTService
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership


@pytest.fixture(autouse=True)
def isolate_api_cache(settings):
    settings.CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": f"accounts-api-tests-{uuid.uuid4()}",
        }
    }


@pytest.fixture
def client():
    from rest_framework.test import APIClient
    return APIClient()


def _activate_and_member(user, tenant, role=UserRole.BUSINESS_OWNER):
    user.status = UserStatus.ACTIVE
    user.is_active = True
    user.is_email_verified = True
    user.set_password("StrongPass!123")
    user.save()
    if not TenantMembership.objects.filter(user=user, tenant=tenant).exists():
        TenantMembership.objects.create_membership(
            tenant=tenant, user=user, role=role,
            status=MembershipStatus.ACTIVE, is_active=True,
        )
    return user


@pytest.fixture
def active_tenant_user(db, tenant, owner_user):
    """User with active membership in `tenant`. Password: StrongPass!123."""
    return _activate_and_member(owner_user, tenant)


@pytest.fixture
def authenticated_tenant_client(client, tenant, active_tenant_user):
    """Client with a valid tenant-scoped JWT for active_tenant_user."""
    login = client.post(
        f"/api/t/{tenant.slug}/accounts/auth/login/",
        {"email": active_tenant_user.email, "password": "StrongPass!123"},
        content_type="application/json",
    )
    assert login.status_code == 200, login.json()
    token = login.json()["data"]["tokens"]["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


@pytest.fixture
def platform_superadmin(db):
    from apps.accounts.models import User
    return User.objects.create_platform_superadmin(
        email="platform@test.local",
        username="platform",
        password="StrongPass!123",
    )


@pytest.fixture
def authenticated_platform_client(client, platform_superadmin):
    """Client with a valid platform-scoped JWT."""
    login = client.post(
        "/api/auth/login/",
        {"email": platform_superadmin.email, "password": "StrongPass!123"},
        content_type="application/json",
    )
    assert login.status_code == 200, login.json()
    token = login.json()["data"]["tokens"]["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


def extract_error_code(response):
    """Convenience: return error code or None."""
    body = response.json() if response.content else {}
    return body.get("error", {}).get("code")