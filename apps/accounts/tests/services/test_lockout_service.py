import pytest
from django.utils import timezone

from apps.accounts.constants import LOGIN_ATTEMPT_MAX_FAILURES, UserStatus
from apps.accounts.exceptions import AccountLockedError
from apps.accounts.services.security.lockout import LockoutService
from apps.accounts.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


class TestLockout:
    def test_apply_failed_login_increments_count(self):
        user = UserFactory()
        LockoutService.apply_failed_login(user=user)
        user.refresh_from_db()
        assert user.failed_login_count == 1

    def test_apply_locks_after_threshold(self):
        user = UserFactory()
        for _ in range(LOGIN_ATTEMPT_MAX_FAILURES):
            LockoutService.apply_failed_login(user=user)
        user.refresh_from_db()
        assert user.status == UserStatus.LOCKED
        assert user.locked_until > timezone.now()

    def test_assert_not_locked_raises_for_locked_user(self):
        user = UserFactory(status=UserStatus.LOCKED, locked_until=timezone.now() + timezone.timedelta(minutes=30))
        with pytest.raises(AccountLockedError):
            LockoutService.assert_not_locked(user=user)

    def test_clear_unlocks_user(self):
        user = UserFactory(status=UserStatus.LOCKED, locked_until=timezone.now() + timezone.timedelta(minutes=30))
        LockoutService.clear(user=user)
        user.refresh_from_db()
        assert user.status == UserStatus.ACTIVE
        assert user.locked_until is None