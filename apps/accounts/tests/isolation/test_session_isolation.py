import pytest

from apps.accounts.constants import SessionStatus
from apps.accounts.exceptions import SessionNotFoundError
from apps.accounts.models import Session
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestSessionTenantIsolation:
    def test_session_in_tenant_a_not_visible_from_tenant_b(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        session_a = SessionService.create_session(user=user, tenant=tenant_a)

        # Same user, different tenant: not visible
        assert not Session.objects.for_tenant(tenant_b).filter(pk=session_a.pk).exists()
        assert Session.objects.for_tenant(tenant_a).filter(pk=session_a.pk).exists()

    def test_get_session_scoped_to_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant_a)

        # get_session must return None for tenant_b
        assert SessionService.get_session(user=user, tenant=tenant_b, session_id=str(session.id)) is None
        assert SessionService.get_session(user=user, tenant=tenant_a, session_id=str(session.id)) is not None

    def test_revoke_from_wrong_tenant_fails(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant_a)

        with pytest.raises(SessionNotFoundError):
            SessionService.revoke_session(
                user=user, tenant=tenant_b, session_id=str(session.id),
            )

        # Session must still be active
        session.refresh_from_db()
        assert session.status == SessionStatus.ACTIVE

    def test_validate_session_scoped_to_tenant(self, two_tenants):
        tenant_a, tenant_b = two_tenants
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant_a)

        with pytest.raises(Exception):
            SessionService.validate_session(tenant=tenant_b, session_id=str(session.id))

        # Works with the correct tenant
        assert SessionService.validate_session(
            tenant=tenant_a, session_id=str(session.id),
        ).id == session.id

    def test_validate_returns_404_for_missing_tenant_context(self, two_tenants):
        tenant_a, _ = two_tenants
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant_a)

        from apps.accounts.exceptions import TenantContextMissingError
        with pytest.raises(TenantContextMissingError):
            SessionService.validate_session(tenant=None, session_id=str(session.id))