from django.utils import timezone

from apps.accounts.constants import LOGIN_ATTEMPT_LOCKOUT_DURATION, LOGIN_ATTEMPT_LOCKOUT_WINDOW, LOGIN_ATTEMPT_MAX_FAILURES, UserStatus
from apps.accounts.exceptions import AccountLockedError
from apps.accounts.models.user import User
from apps.accounts.services.security.login_attempt import LoginAttemptService


class LockoutService:
    @staticmethod
    def evaluate_user(*, user):
        if user is None:
            return {"locked": False}
        if user.is_locked:
            return {"locked": True, "locked_until": user.locked_until, "reason": "manual_or_previous"}
        failures = LoginAttemptService.count_recent_failures(email=user.email, window_seconds=LOGIN_ATTEMPT_LOCKOUT_WINDOW)
        if failures >= LOGIN_ATTEMPT_MAX_FAILURES:
            return {"locked": True, "failure_count": failures, "window_seconds": LOGIN_ATTEMPT_LOCKOUT_WINDOW, "reason": "too_many_failures"}
        return {"locked": False, "failure_count": failures, "window_seconds": LOGIN_ATTEMPT_LOCKOUT_WINDOW}

    @staticmethod
    def assert_not_locked(*, user):
        result = LockoutService.evaluate_user(user=user)
        if result["locked"]:
            details = {}
            if result.get("locked_until"):
                details["locked_until"] = result["locked_until"].isoformat()
            raise AccountLockedError(details=details)

    @staticmethod
    def apply_failed_login(*, user):
        user.record_failed_login(max_failures=LOGIN_ATTEMPT_MAX_FAILURES, lockout_duration_seconds=LOGIN_ATTEMPT_LOCKOUT_DURATION)
        if user.is_locked:
            user.status = UserStatus.LOCKED
            user.save(update_fields=["status", "updated_at"])
        return user

    @staticmethod
    def clear(*, user):
        user.unlock()
        return {"unlocked": True}

    @staticmethod
    def cleanup(*, retention_days):
        return LoginAttemptService.purge_old(retention_days=retention_days)