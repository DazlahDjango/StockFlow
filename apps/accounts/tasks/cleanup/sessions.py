from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import SESSION_RETENTION_DAYS, SessionStatus
from apps.accounts.models.session import Session
from apps.accounts.tasks.base import shared_task


def beat_schedule():
    return {"accounts.cleanup.sessions": {"task": "accounts.cleanup.expire_sessions", "schedule": 3600.0}}


@shared_task(bind=True, name="accounts.cleanup.expire_sessions", autoretry_for=(Exception,), max_retries=2, default_retry_delay=60, acks_late=True)
def cleanup_expired_sessions(self, batch_size=500):
    now = timezone.now()
    retention_cutoff = now - timedelta(days=SESSION_RETENTION_DAYS)
    total_expired = 0
    total_purged = 0
    last_id = None
    while True:
        qs = Session.objects.filter(expires_at__lte=now, status=SessionStatus.ACTIVE).order_by("pk")
        if last_id is not None:
            qs = qs.filter(pk__gt=last_id)
        batch = list(qs.values_list("pk", flat=True)[:batch_size])
        if not batch:
            break
        total_expired += Session.objects.filter(pk__in=batch).update(status=SessionStatus.EXPIRED)
        last_id = batch[-1]
    while True:
        qs = Session.all_objects.filter(expires_at__lt=retention_cutoff).order_by("pk")
        batch = list(qs.values_list("pk", flat=True)[:batch_size])
        if not batch:
            break
        purged, _ = Session.all_objects.filter(pk__in=batch).hard_delete()
        total_purged += purged
    return {"expired": total_expired, "purged": total_purged}