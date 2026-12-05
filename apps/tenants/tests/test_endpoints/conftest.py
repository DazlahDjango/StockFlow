import pytest
from rest_framework.test import APIClient

from apps.accounts.constants import UserStatus
from apps.accounts.models import User
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership
from apps.tenants.services import create_tenant
from apps.tenants.tests.factories import UserFactory


@pytest.fixture
def user_a(db):
    return User.objects.create_user(email="alice@api-test.local", username="alice_api", password="test-pass-123")


@pytest.fixture
def user_b(db):
    return User.objects.create_user(email="bob@api-test.local", username="bob_api", password="test-pass-123")


@pytest.fixture
def admin_user(db):
    return User.objects.create_user(email="admin@api-test.local", username="admin_api", password="test-pass-123")


@pytest.fixture
def tenant_a(user_a):
    return create_tenant(actor=user_a, slug="tenant-api-a", name="Tenant A")


@pytest.fixture
def tenant_b(user_b):
    return create_tenant(actor=user_b, slug="tenant-api-b", name="Tenant B")


@pytest.fixture
def client_for():
    def _make(user, tenant=None):
        client = APIClient()
        if tenant is None:
            client.force_authenticate(user=user)
            return client

        from apps.accounts.services.auth.jwt import JWTService
        from apps.accounts.services.auth.session import SessionService

        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.is_email_verified = True
        user.save(update_fields=["status", "is_active", "is_email_verified"])
        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        return client
    return _make


@pytest.fixture
def client_a(client_for, user_a, tenant_a):
    return client_for(user_a, tenant_a)


@pytest.fixture
def client_b(client_for, user_b, tenant_b):
    return client_for(user_b, tenant_b)


@pytest.fixture
def global_client_a(client_for, user_a):
    return client_for(user_a)


@pytest.fixture
def anon_client():
    return APIClient()


@pytest.fixture
def member_in_tenant_a(tenant_a):
    extra = UserFactory(email="member-in-a@api-test.local")
    return TenantMembership.objects.create_membership(
        tenant=tenant_a, user=extra, role=UserRole.SALES_REPRESENTATIVE,
        status=MembershipStatus.ACTIVE, is_active=True,
    )


@pytest.fixture
def admin_membership_in_tenant_a(tenant_a):
    extra = UserFactory(email="admin-in-a@api-test.local")
    return TenantMembership.objects.create_membership(
        tenant=tenant_a, user=extra, role=UserRole.SYSTEM_ADMIN,
        status=MembershipStatus.ACTIVE, is_active=True,
    )