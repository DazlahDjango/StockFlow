import pytest
from apps.accounts.constants import UserStatus


@pytest.fixture
def user(db):
    from apps.accounts.tests.factories import UserFactory
    return UserFactory()


@pytest.fixture
def admin_user(db):
    from apps.accounts.tests.factories import UserFactory
    return UserFactory(is_staff=True)


@pytest.fixture
def superuser(db):
    from apps.accounts.tests.factories import UserFactory
    return UserFactory(is_staff=True, is_superuser=True)


@pytest.fixture
def tenant(admin_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=admin_user, slug="accounts-test", name="Accounts Test Tenant")


@pytest.fixture
def other_tenant(user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=user, slug="accounts-other", name="Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def api_client_for(tenant):
    from rest_framework.test import APIClient
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService

    def _build(user):
        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.is_email_verified = True
        user.save(update_fields=["status", "is_active", "is_email_verified"])

        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        return client

    return _build


@pytest.fixture
def unauthenticated_client():
    from rest_framework.test import APIClient
    return APIClient()