from celery import shared_task
from django.db.models import Count, Q

from apps.tenants.constants import MembershipStatus, QuotaKey
from apps.tenants.models import TenantMembership, TenantQuota


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def recalculate_tenant_quota(self, tenant_id, key):
    from apps.tenants.models import Tenant
    tenant = Tenant.objects.filter(pk=tenant_id).first()
    if tenant is None:
        return {"tenant_id": tenant_id, "status": "tenant_missing"}
    actual = _compute_usage(tenant_id, key)
    updated = TenantQuota.objects.filter(tenant_id=tenant_id, key=key).update(used=actual)
    return {"tenant_id": tenant_id, "key": key, "used": actual, "updated": updated}


@shared_task(bind=True, max_retries=3, default_retry_delay=300)
def recalculate_all_quotas(self):
    tenant_ids = list(TenantQuota.objects.values_list("tenant_id", flat=True).distinct())
    total = 0
    for tenant_id in tenant_ids:
        for key in (QuotaKey.USERS,):
            actual = _compute_usage(tenant_id, key)
            total += TenantQuota.objects.filter(tenant_id=tenant_id, key=key).update(used=actual)
    return {"tenants": len(tenant_ids), "rows_updated": total}


def _compute_usage(tenant_id, key):
    if key == QuotaKey.USERS:
        return TenantMembership.objects.filter(tenant_id=tenant_id, status=MembershipStatus.ACTIVE, is_active=True).count()
    return 0