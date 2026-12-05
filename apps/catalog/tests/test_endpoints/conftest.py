# apps/catalog/tests/test_endpoints/conftest.py

import pytest
from rest_framework.test import APIClient

from apps.accounts.constants import UserStatus


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, owner_user, tenant):
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService

    owner_user.status = UserStatus.ACTIVE
    owner_user.is_active = True
    owner_user.is_email_verified = True
    owner_user.save(update_fields=["status", "is_active", "is_email_verified"])

    session = SessionService.create_session(user=owner_user, tenant=tenant)
    tokens = JWTService.issue_tokens(user=owner_user, tenant=tenant, session=session)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return api_client


@pytest.fixture
def tenant_url(tenant):
    def _build(path):
        return f"/api/t/{tenant.slug}/catalog/{path.lstrip('/')}"
    return _build


@pytest.fixture
def other_tenant_url(other_tenant):
    def _build(path):
        return f"/api/t/{other_tenant.slug}/catalog/{path.lstrip('/')}"
    return _build