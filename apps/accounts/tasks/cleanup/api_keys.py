from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import APIKeyStatus
from apps.accounts.models.api_key import APIKey
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.cleanup.api_keys": {"task": "accounts.cleanup.expire_api_keys", "schedule": 3600.0}}


@tenant_task(name="accounts.cleanup.expire_api_keys", max_retries=1, default_retry_delay=120)
def cleanup_expired_api_keys(self, tenant_id=None):
    now = timezone.now()
    expired = APIKey.objects.for_tenant_id(tenant_id).filter(expires_at__lte=now, status=APIKeyStatus.ACTIVE).update(status=APIKeyStatus.EXPIRED)
    retention_cutoff = now - timedelta(days=90)
    purged, _ = APIKey.all_objects.for_tenant_id(tenant_id).filter(expires_at__lt=retention_cutoff).hard_delete()
    return {"tenant_id": str(tenant_id), "expired": expired, "purged": purged}