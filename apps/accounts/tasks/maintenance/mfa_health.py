from datetime import timedelta

from django.utils import timezone

from apps.accounts.constants import MFAType
from apps.accounts.models.mfa import MFADevice
from apps.accounts.tasks.base import tenant_task


def beat_schedule():
    return {"accounts.maintenance.mfa_health": {"task": "accounts.maintenance.flag_stale_mfa_devices", "schedule": 604800.0}}


@tenant_task(name="accounts.maintenance.flag_stale_mfa_devices", max_retries=1, default_retry_delay=300)
def flag_stale_mfa_devices(self, tenant_id=None, staleness_days=180):
    cutoff = timezone.now() - timedelta(days=staleness_days)
    stale = MFADevice.objects.for_tenant_id(tenant_id).filter(is_active=True, mfa_type__in=[MFAType.TOTP, MFAType.SMS, MFAType.EMAIL]).filter(last_used_at__lt=cutoff)
    stale_ids = list(stale.values_list("id", flat=True))
    return {"tenant_id": str(tenant_id), "stale_device_ids": [str(i) for i in stale_ids], "count": len(stale_ids), "staleness_days": staleness_days}