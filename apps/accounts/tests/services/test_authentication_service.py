import pytest
from django.utils import timezone
from apps.accounts.constants import (
    LOGIN_ATTEMPT_MAX_FAILURES,
    LoginAttemptResult,
    SessionStatus,
    UserStatus,
    UserType,
    TokenScope,
)
from apps.accounts.exceptions import (
    AccountArchivedError,
    AccountInactiveError,
    AccountLockedError,
    AccountSuspendedError,
    AccountUnverifiedError,
    InvalidCredentialsError,
    TenantContextMissingError,
)
from apps.accounts.models import LoginAttempt, Session
from apps.accounts.services.auth.authentication import AuthenticationService
from apps.accounts.tests.factories import UserFactory
from apps.common.constants import UserRole
from apps.tenants.constants import MembershipStatus
from apps.tenants.models import TenantMembership
from rest_framework_simplejwt.tokens import AccessToken

pytestmark = pytest.mark.django_db


def add_tenant_membership(*, tenant, user):
    return TenantMembership.objects.create_membership(
        tenant=tenant,
        user=user,
        role=UserRole.WAREHOUSE_STAFF,
        status=MembershipStatus.ACTIVE,
        is_active=True,
    )


def create_platform_admin(*, password="StrongPass!123", **overrides):
    return UserFactory(
        password=password,
        user_type=UserType.PLATFORM,
        is_staff=True,
        is_superuser=True,
        **overrides,
    )


class TestLoginHappyPath:
    def test_login_success_creates_session_and_returns_tokens(self, tenant):
        user = UserFactory(
            status=UserStatus.ACTIVE,
            is_email_verified=True,
            password="StrongPass!123",
        )
        add_tenant_membership(tenant=tenant, user=user)
        result = AuthenticationService.login(
            email=user.email,
            password="StrongPass!123",
            tenant=tenant,
            ip_address="10.0.0.1",
            user_agent="pytest",
        )

        assert result["mfa_required"] is False
        assert "tokens" in result
        assert result["tokens"]["access"]
        assert result["session"].status == SessionStatus.ACTIVE
        assert result["session"].user_id == user.id
        assert result["user"].last_login_ip == "10.0.0.1"
        assert result["user"].failed_login_count == 0


class TestLoginRejections:
    def test_login_without_tenant_raises(self):
        with pytest.raises(TenantContextMissingError):
            AuthenticationService.login(email="x@x.com", password="x", tenant=None)

    def test_login_with_missing_credentials(self, tenant):
        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login(email="", password="", tenant=tenant)

    def test_login_with_unknown_email(self, tenant):
        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login(email="ghost@x.com", password="whatever", tenant=tenant)
        assert LoginAttempt.objects.filter(email="ghost@x.com", result=LoginAttemptResult.INVALID_CREDENTIALS).exists()

    def test_login_with_wrong_password_increments_failed_count(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login(email=user.email, password="WrongPass!999", tenant=tenant)

        user.refresh_from_db()
        assert user.failed_login_count == 1

    def test_login_locks_account_after_max_failures(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        for _ in range(LOGIN_ATTEMPT_MAX_FAILURES):
            with pytest.raises(InvalidCredentialsError):
                AuthenticationService.login(email=user.email, password="WrongPass!999", tenant=tenant)

        user.refresh_from_db()
        assert user.is_locked is True

        with pytest.raises(AccountLockedError):
            AuthenticationService.login(email=user.email, password="StrongPass!123", tenant=tenant)

    def test_login_with_suspended_user_raises(self, tenant):
        user = UserFactory(status=UserStatus.SUSPENDED, is_email_verified=True)
        add_tenant_membership(tenant=tenant, user=user)
        with pytest.raises(AccountSuspendedError):
            AuthenticationService.login(email=user.email, password="x", tenant=tenant)

    def test_login_with_archived_user_raises(self, tenant):
        user = UserFactory(status=UserStatus.ARCHIVED, is_email_verified=True)
        with pytest.raises(AccountArchivedError):
            AuthenticationService.login(email=user.email, password="x", tenant=tenant)

    def test_login_with_inactive_user_raises(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True, is_active=False)
        with pytest.raises(AccountInactiveError):
            AuthenticationService.login(email=user.email, password="x", tenant=tenant)

    def test_login_with_unverified_user_raises(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=False)
        user.set_password("StrongPass!123")
        user.save()
        with pytest.raises(AccountUnverifiedError):
            AuthenticationService.login(email=user.email, password="StrongPass!123", tenant=tenant)


class TestMfaFlow:
    def test_login_returns_mfa_token_when_mfa_enabled(self, tenant):
        from apps.accounts.services.auth.mfa import MFAService

        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        import pyotp
        code = pyotp.TOTP(enroll["secret"]).now()
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=code)
        user.refresh_from_db()
        assert user.is_mfa_enabled is True

        result = AuthenticationService.login(email=user.email, password="StrongPass!123", tenant=tenant)
        assert result["mfa_required"] is True
        assert result["mfa_token"]

    def test_verify_mfa_success_completes_login(self, tenant):
        from apps.accounts.services.auth.mfa import MFAService
        import pyotp

        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        enroll = MFAService.enroll_totp(user=user, tenant=tenant)
        code = pyotp.TOTP(enroll["secret"]).now()
        MFAService.confirm_totp(user=user, tenant=tenant, device_id=enroll["device_id"], code=code)

        first = AuthenticationService.login(email=user.email, password="StrongPass!123", tenant=tenant)
        assert first["mfa_required"] is True

        result = AuthenticationService.verify_mfa(
            mfa_token=first["mfa_token"],
            code=pyotp.TOTP(enroll["secret"]).now(),
            tenant=tenant,
        )
        assert "tokens" in result
        assert result["user"].id == user.id


class TestLogout:
    def test_logout_revokes_current_session(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        login = AuthenticationService.login(email=user.email, password="StrongPass!123", tenant=tenant)
        session_id = str(login["session"].id)

        result = AuthenticationService.logout(user=user, session_id=session_id, tenant=tenant)
        assert result["logged_out"] is True
        login["session"].refresh_from_db()
        assert login["session"].status == SessionStatus.LOGGED_OUT


class TestLockoutCheck:
    def test_check_lockout_returns_failure_count(self, tenant):
        user = UserFactory(status=UserStatus.ACTIVE, is_email_verified=True)
        user.set_password("StrongPass!123")
        user.save()
        add_tenant_membership(tenant=tenant, user=user)

        for _ in range(2):
            try:
                AuthenticationService.login(email=user.email, password="Wrong!", tenant=tenant)
            except InvalidCredentialsError:
                pass

        result = AuthenticationService.check_lockout(email=user.email, tenant=tenant)
        assert result["failure_count"] >= 2
        assert result["locked"] is False


class TestPlatformLogin:
    def test_platform_admin_login_creates_platform_session_and_tokens(self):
        user = create_platform_admin()
        result = AuthenticationService.login_platform(
            email=user.email,
            password="StrongPass!123",
            ip_address="10.0.0.2",
            user_agent="pytest-platform",
        )

        access = AccessToken(result["tokens"]["access"])
        assert result["mfa_required"] is False
        assert result["user"].pk == user.pk
        assert result["session"].tenant_id is None
        assert result["session"].status == SessionStatus.ACTIVE
        assert access["scope"] == TokenScope.PLATFORM
        assert "tenant_id" not in access
        assert LoginAttempt.objects.filter(
            user=user,
            result=LoginAttemptResult.SUCCESS,
        ).exists()

    def test_platform_login_rejects_tenant_admin(self):
        user = UserFactory(password="StrongPass!123")

        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login_platform(
                email=user.email,
                password="StrongPass!123",
            )

        assert not Session.objects.platform().by_user(user).exists()

    def test_platform_wrong_password_records_failure(self):
        user = create_platform_admin()

        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.login_platform(
                email=user.email,
                password="WrongPass!999",
            )

        user.refresh_from_db()
        assert user.failed_login_count == 1
        assert LoginAttempt.objects.filter(
            user=user,
            result=LoginAttemptResult.INVALID_CREDENTIALS,
            failure_reason="bad_password",
        ).exists()

    def test_platform_mfa_login_completes_without_tenant_context(self):
        import pyotp
        from apps.accounts.services.auth.mfa import MFAService

        user = create_platform_admin()
        enrollment = MFAService.enroll_totp(user=user, tenant=None)
        MFAService.confirm_totp(
            user=user,
            tenant=None,
            device_id=enrollment["device_id"],
            code=pyotp.TOTP(enrollment["secret"]).now(),
        )

        pending = AuthenticationService.login_platform(
            email=user.email,
            password="StrongPass!123",
        )
        assert pending["mfa_required"] is True
        assert pending["mfa_token"]

        result = AuthenticationService.verify_mfa(
            mfa_token=pending["mfa_token"],
            code=pyotp.TOTP(enrollment["secret"]).now(),
            tenant=None,
        )
        access = AccessToken(result["tokens"]["access"])
        assert result["session"].tenant_id is None
        assert access["scope"] == TokenScope.PLATFORM
        assert "tenant_id" not in access

    def test_platform_invalid_mfa_code_records_failure(self):
        import pyotp
        from apps.accounts.services.auth.mfa import MFAService

        user = create_platform_admin()
        enrollment = MFAService.enroll_totp(user=user, tenant=None)
        MFAService.confirm_totp(
            user=user,
            tenant=None,
            device_id=enrollment["device_id"],
            code=pyotp.TOTP(enrollment["secret"]).now(),
        )
        pending = AuthenticationService.login_platform(
            email=user.email,
            password="StrongPass!123",
        )

        with pytest.raises(InvalidCredentialsError):
            AuthenticationService.verify_mfa(
                mfa_token=pending["mfa_token"],
                code="not-a-code",
                tenant=None,
            )

        user.refresh_from_db()
        assert user.failed_login_count == 1
        assert LoginAttempt.objects.filter(
            user=user,
            result=LoginAttemptResult.INVALID_MFA,
            failure_reason="invalid_mfa",
        ).exists()