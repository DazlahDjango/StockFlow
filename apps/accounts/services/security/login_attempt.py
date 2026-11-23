from django.db import transaction
from django.utils import timezone

from apps.accounts.constants import LOGIN_ATTEMPT_LOCKOUT_WINDOW, LOGIN_ATTEMPT_RETENTION_DAYS, LoginAttemptResult
from apps.accounts.models.login_attempt import LoginAttempt


class LoginAttemptService:
    @staticmethod
    @transaction.atomic
    def record(*, email, result, tenant=None, user=None, ip_address=None, user_agent="", device_id="", failure_reason="", metadata=None):
        payload = {"tenant_id": str(tenant.id)} if tenant else {}
        if metadata:
            payload.update(metadata)
        return LoginAttempt.objects.create(email=(email or "").strip().lower(), user=user, result=result, ip_address=ip_address, user_agent=(user_agent or "")[:500], device_id=(device_id or "")[:128], failure_reason=(failure_reason or "")[:255], metadata=payload)

    @staticmethod
    def count_recent_failures(*, email, window_seconds=LOGIN_ATTEMPT_LOCKOUT_WINDOW):
        cutoff = timezone.now() - timezone.timedelta(seconds=window_seconds)
        return LoginAttempt.objects.by_email(email).failed().filter(created_at__gte=cutoff).count()

    @staticmethod
    def count_recent_failures_by_ip(*, ip_address, window_seconds=LOGIN_ATTEMPT_LOCKOUT_WINDOW):
        if not ip_address:
            return 0
        cutoff = timezone.now() - timezone.timedelta(seconds=window_seconds)
        return LoginAttempt.objects.by_ip(ip_address).failed().filter(created_at__gte=cutoff).count()

    @staticmethod
    def recent_activity(*, email, limit=20):
        return LoginAttempt.objects.by_email(email).alive().newest_first()[:limit]

    @staticmethod
    @transaction.atomic
    def purge_old(retention_days=LOGIN_ATTEMPT_RETENTION_DAYS):
        cutoff = timezone.now() - timezone.timedelta(days=retention_days)
        deleted, _ = LoginAttempt.all_objects.filter(created_at__lt=cutoff).delete()
        return deleted

    @staticmethod
    def summarize_for_email(*, email):
        cutoff = timezone.now() - timezone.timedelta(seconds=LOGIN_ATTEMPT_LOCKOUT_WINDOW)
        base = LoginAttempt.objects.by_email(email).filter(created_at__gte=cutoff)
        return {
            "success": base.filter(result=LoginAttemptResult.SUCCESS).count(),
            "invalid_credentials": base.filter(result=LoginAttemptResult.INVALID_CREDENTIALS).count(),
            "invalid_mfa": base.filter(result=LoginAttemptResult.INVALID_MFA).count(),
            "locked": base.filter(result=LoginAttemptResult.LOCKED).count(),
            "window_seconds": LOGIN_ATTEMPT_LOCKOUT_WINDOW,
        }