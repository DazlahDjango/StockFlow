import pytest
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.accounts.constants import SessionStatus, TokenScope, UserType
from apps.accounts.exceptions import InvalidTokenError, TokenRevokedError
from apps.accounts.models import Session
from apps.accounts.services.auth.jwt import JWTService
from apps.accounts.services.auth.session import SessionService
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership

pytestmark = pytest.mark.django_db


def add_tenant_membership(*, tenant, user):
    return TenantMembership.objects.create_membership(
        tenant=tenant,
        user=user,
        role=UserRole.WAREHOUSE_STAFF,
        status=MembershipStatus.ACTIVE,
        is_active=True,
    )


class TestIssueTokens:
    def test_issue_tokens_persists_jtis_to_session(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)

        session.refresh_from_db()
        assert session.token_jti == AccessToken(tokens["access"])["jti"]
        assert session.refresh_jti == RefreshToken(tokens["refresh"])["jti"]
        assert tokens["token_type"] == "Bearer"
        assert tokens["expires_in"] > 0

    def test_issue_mfa_token_has_purpose_claim(self, tenant):
        user = UserFactory()
        token = JWTService.issue_mfa_token(user=user, tenant=tenant)
        payload = JWTService.decode_mfa_token(token)
        assert payload["user_id"] == str(user.id)
        assert payload["tenant_id"] == str(tenant.id)

    def test_decode_mfa_token_rejects_non_mfa_token(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        with pytest.raises(InvalidTokenError):
            JWTService.decode_mfa_token(tokens["access"])


class TestRefresh:
    def test_refresh_tokens_rotates_and_persists(self, tenant):
        user = UserFactory()
        add_tenant_membership(tenant=tenant, user=user)
        session = SessionService.create_session(user=user, tenant=tenant)
        issued = JWTService.issue_tokens(user=user, tenant=tenant, session=session)

        refreshed = JWTService.refresh_tokens(refresh_token=issued["refresh"], tenant=tenant)
        assert refreshed["access"] != issued["access"]
        assert refreshed["refresh"] != issued["refresh"]

        session.refresh_from_db()
        assert session.refresh_jti != ""
        with pytest.raises(TokenRevokedError):
            JWTService.refresh_tokens(refresh_token=issued["refresh"], tenant=tenant)

    def test_blacklist_refresh_invalidates_the_session_refresh_jti(self, tenant):
        user = UserFactory()
        add_tenant_membership(tenant=tenant, user=user)
        session = SessionService.create_session(user=user, tenant=tenant)
        issued = JWTService.issue_tokens(user=user, tenant=tenant, session=session)

        assert JWTService.blacklist_refresh(refresh_token=issued["refresh"]) is True
        session.refresh_from_db()
        assert session.refresh_jti == ""
        with pytest.raises(TokenRevokedError):
            JWTService.refresh_tokens(refresh_token=issued["refresh"], tenant=tenant)

    def test_refresh_with_invalid_token_raises(self, tenant):
        with pytest.raises(InvalidTokenError):
            JWTService.refresh_tokens(refresh_token="garbage", tenant=tenant)

    def test_refresh_with_revoked_session_raises(self, tenant):
        user = UserFactory()
        session = SessionService.create_session(user=user, tenant=tenant)
        issued = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        session.revoke(reason="security_event")

        with pytest.raises(TokenRevokedError):
            JWTService.refresh_tokens(refresh_token=issued["refresh"], tenant=tenant)


class TestRevokeAll:
    def test_revoke_all_user_sessions(self, tenant):
        user = UserFactory()
        sessions = [SessionService.create_session(user=user, tenant=tenant) for _ in range(3)]
        count = JWTService.revoke_all_user_sessions(user=user, tenant=tenant)
        assert count == 3
        for session in sessions:
            session.refresh_from_db()
        assert all(s.status == SessionStatus.REVOKED for s in sessions)


class TestPlatformRefresh:
    def test_platform_refresh_rotates_tokens_without_tenant(self):
        user = UserFactory(
            user_type=UserType.PLATFORM,
            is_staff=True,
            is_superuser=True,
        )
        session = SessionService.create_platform_session(user=user)
        issued = JWTService.issue_platform_tokens(user=user, session=session)

        refreshed = JWTService.refresh_tokens(
            refresh_token=issued["refresh"],
            tenant=None,
        )

        access = AccessToken(refreshed["access"])
        refresh = RefreshToken(refreshed["refresh"])
        assert access["scope"] == TokenScope.PLATFORM
        assert refresh["scope"] == TokenScope.PLATFORM
        assert "tenant_id" not in access
        session.refresh_from_db()
        assert session.refresh_jti == refresh["jti"]
        with pytest.raises(TokenRevokedError):
            JWTService.refresh_tokens(refresh_token=issued["refresh"], tenant=None)