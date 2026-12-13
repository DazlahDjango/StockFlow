import pytest
from django.utils import timezone

from apps.accounts.constants import SessionRevokeReason, SessionStatus
from apps.accounts.exceptions import SessionNotFoundError, SessionRevokedError, TenantContextMissingError
from apps.accounts.models import Session
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestCreateSession:
    def test_create_session_with_tenant(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant, ip_address="10.0.0.1")
        assert session.status == SessionStatus.ACTIVE
        assert session.tenant_id == tenant.id
        assert session.ip_address == "10.0.0.1"

    def test_create_session_without_tenant_raises(self):
        user = UserFactory()
        with pytest.raises(TenantContextMissingError):
            SessionService.create_session(user=user, tenant=None)


class TestRevoke:
    def test_revoke_marks_session_revoked(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        result = SessionService.revoke_session(user=user, tenant=tenant, session_id=str(session.id))
        session.refresh_from_db()
        assert session.status == SessionStatus.REVOKED
        assert session.revoke_reason == SessionRevokeReason.USER_REVOKED

    def test_revoke_unknown_raises(self, tenant):
        user = UserFactory()
        with pytest.raises(SessionNotFoundError):
            SessionService.revoke_session(user=user, tenant=tenant, session_id="00000000-0000-0000-0000-000000000000")


class TestRevokeAll:
    def test_revoke_all_skips_current(self, tenant):
        user = UserFactory()
        current = SessionService.create_session(user=user, tenant=tenant)
        other = SessionService.create_session(user=user, tenant=tenant)
        count = SessionService.revoke_all(user=user, tenant=tenant, exclude_session_id=str(current.id))
        assert count == 1
        current.refresh_from_db()
        other.refresh_from_db()
        assert current.status == SessionStatus.ACTIVE
        assert other.status == SessionStatus.REVOKED


class TestValidateSession:
    def test_validate_active_session(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        assert SessionService.validate_session(tenant=tenant, session_id=str(session.id)).id == session.id

    def test_validate_revoked_session_raises(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        session.revoke(reason="security_event")
        with pytest.raises(SessionRevokedError):
            SessionService.validate_session(tenant=tenant, session_id=str(session.id))


class TestCleanup:
    def test_cleanup_expires_expired_sessions(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        session.expires_at = timezone.now() - timezone.timedelta(hours=1)
        session.save()
        count = SessionService.cleanup_expired(tenant=tenant)
        assert count >= 1
        session.refresh_from_db()
        assert session.status == SessionStatus.EXPIRED