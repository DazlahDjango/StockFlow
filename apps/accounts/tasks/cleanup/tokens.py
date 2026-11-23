from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import VerificationStatus
from apps.accounts.models.email_verification import EmailVerification
from apps.accounts.models.password_reset import PasswordReset
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.cleanup.tokens": {"task": "accounts.cleanup.purge_expired_tokens", "schedule": 3600.0}}


@tenant_task(name="accounts.cleanup.purge_expired_tokens", max_retries=1, default_retry_delay=120)
def cleanup_expired_tokens(self, tenant_id=None):
    now = timezone.now()
    retention_cutoff = now - timedelta(days=90)
    ev_soft = EmailVerification.all_objects.filter(expires_at__lt=now, status=VerificationStatus.PENDING).update(status=VerificationStatus.EXPIRED)
    pr_soft = PasswordReset.all_objects.filter(expires_at__lt=now, status="pending").update(status="expired")
    ev_purged, _ = EmailVerification.all_objects.filter(expires_at__lt=retention_cutoff).hard_delete()
    pr_purged, _ = PasswordReset.all_objects.filter(expires_at__lt=retention_cutoff).hard_delete()
    return {"tenant_id": str(tenant_id), "email_verifications_expired": ev_soft, "password_resets_expired": pr_soft, "email_verifications_purged": ev_purged, "password_resets_purged": pr_purged}