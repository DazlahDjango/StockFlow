from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import LOGIN_ATTEMPT_RETENTION_DAYS
from apps.accounts.models.login_attempt import LoginAttempt
from apps.accounts.tasks.base import shared_task


def beat_schedule():
    return {"accounts.cleanup.login_attempts": {"task": "accounts.cleanup.purge_login_attempts", "schedule": 86400.0}}


@shared_task(bind=True, name="accounts.cleanup.purge_login_attempts", autoretry_for=(Exception,), max_retries=1, default_retry_delay=120, acks_late=True)
def cleanup_old_login_attempts(self, batch_size=1000):
    cutoff = timezone.now() - timedelta(days=LOGIN_ATTEMPT_RETENTION_DAYS)
    total_purged = 0
    while True:
        batch = list(LoginAttempt.all_objects.filter(created_at__lt=cutoff).order_by("pk").values_list("pk", flat=True)[:batch_size])
        if not batch:
            break
        purged, _ = LoginAttempt.all_objects.filter(pk__in=batch).hard_delete()
        total_purged += purged
    return {"purged": total_purged}