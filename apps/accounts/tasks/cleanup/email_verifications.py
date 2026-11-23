from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.models.email_verification import EmailVerification
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.cleanup.email_verifications": {"task": "accounts.cleanup.expire_email_verifications", "schedule": 3600.0}}


@tenant_task(name="accounts.cleanup.expire_email_verifications", max_retries=1, default_retry_delay=120)
def cleanup_expired_email_verifications(self, tenant_id=None):
    now = timezone.now()
    expired = EmailVerification.objects.filter(expires_at__lt=now, status=VerificationStatus.PENDING).update(status=VerificationStatus.EXPIRED)
    retention_cutoff = now - timedelta(days=90)
    purged, _ = EmailVerification.all_objects.filter(created_at__lt=retention_cutoff).hard_delete()
    return {"tenant_id": str(tenant_id), "expired": expired, "purged": purged}