import pytest
from django.test import TransactionTestCase

from apps.accounts.constants import LOGIN_ATTEMPT_MAX_FAILURES, UserStatus
from apps.accounts.exceptions import InvalidCredentialsError
from apps.accounts.services.auth.authentication import AuthenticationService
from apps.accounts.tests.factories import UserFactory
from apps.tenants.tests.factories import TenantFactory

pytestmark = pytest.mark.concurrency


class TestLockoutConcurrency(TransactionTestCase):
    def setUp(self):
        self.user = UserFactory(
            status=UserStatus.ACTIVE, is_email_verified=True,
            password="StrongPass!123",
        )
        self.tenant = TenantFactory()
        from apps.tenants.models import TenantMembership
        TenantMembership.objects.create_membership(
            tenant=self.tenant, user=self.user, role="tenant_admin",
            status="active", is_active=True,
        )

    def test_concurrent_failed_logins_reach_lockout(self):
        """Fire N concurrent failed logins and assert the counter is not corrupted."""
        from concurrent.futures import ThreadPoolExecutor

        def attempt():
            try:
                AuthenticationService.login(
                    email=self.user.email, password="Wrong!123",
                    tenant=self.tenant,
                )
            except InvalidCredentialsError:
                return True
            return False

        with ThreadPoolExecutor(max_workers=LOGIN_ATTEMPT_MAX_FAILURES) as pool:
            results = list(pool.map(lambda _: attempt(), range(LOGIN_ATTEMPT_MAX_FAILURES)))

        self.user.refresh_from_db()
        assert all(results)
        assert self.user.failed_login_count >= LOGIN_ATTEMPT_MAX_FAILURES
        assert self.user.status == UserStatus.LOCKED


class TestSessionRefreshRace(TransactionTestCase):
    def test_concurrent_refresh_one_wins(self):
        from apps.accounts.services.auth.jwt import JWTService
        from apps.accounts.services.auth.session import SessionService
        from apps.tenants.models import TenantMembership
        from concurrent.futures import ThreadPoolExecutor

        tenant = TenantFactory()
        user = UserFactory()
        TenantMembership.objects.create_membership(
            tenant=tenant, user=user, role="tenant_admin",
            status="active", is_active=True,
        )
        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)

        def refresh(_):
            try:
                return JWTService.refresh_tokens(
                    refresh_token=tokens["refresh"], tenant=tenant,
                )
            except Exception:
                return None

        with ThreadPoolExecutor(max_workers=3) as pool:
            results = list(pool.map(refresh, range(3)))

        successful = [r for r in results if r is not None]
        assert len(successful) == 1, "Only one refresh must succeed for a single-use token"