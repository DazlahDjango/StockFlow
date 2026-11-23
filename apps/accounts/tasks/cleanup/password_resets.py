from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import PasswordResetStatus
from apps.accounts.models.password_reset import PasswordReset
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.cleanup.password_resets": {"task": "accounts.cleanup.expire_password_resets", "schedule": 3600.0}}


@tenant_task(name="accounts.cleanup.expire_password_resets", max_retries=1, default_retry_delay=120)
def cleanup_expired_password_resets(self, tenant_id=None):
    now = timezone.now()
    expired = PasswordReset.objects.filter(expires_at__lt=now, status=PasswordResetStatus.PENDING).update(status=PasswordResetStatus.EXPIRED)
    retention_cutoff = now - timedelta(days=90)
    purged, _ = PasswordReset.all_objects.filter(created_at__lt=retention_cutoff).hard_delete()
    return {"tenant_id": str(tenant_id), "expired": expired, "purged": purged}