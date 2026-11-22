from django.db import transaction

from apps.common.exceptions import BusinessRuleViolation
from apps.tenants.exceptions import QuotaExceeded
from apps.tenants.models import TenantQuota


def check_quota(*, tenant, key, delta=1):
    if tenant is None or not key:
        raise BusinessRuleViolation("Tenant and quota key are required.")
    if delta < 0:
        raise BusinessRuleViolation("Delta must be non-negative.")
    quota = TenantQuota.objects.for_tenant_key(tenant, key)
    if quota is None:
        return True
    return quota.used + delta <= quota.limit


def require_quota(*, tenant, key, delta=1):
    if tenant is None or not key:
        raise BusinessRuleViolation("Tenant and quota key are required.")
    if delta < 0:
        raise BusinessRuleViolation("Delta must be non-negative.")
    quota = TenantQuota.objects.for_tenant_key(tenant, key)
    if quota is None:
        return True
    if quota.used + delta > quota.limit:
        raise QuotaExceeded(details={"key": key, "used": quota.used, "limit": quota.limit, "requested": delta})
    return True


@transaction.atomic
def enforce_quota(*, tenant, key, delta=1):
    if tenant is None or not key:
        raise BusinessRuleViolation("Tenant and quota key are required.")
    if delta < 0:
        raise BusinessRuleViolation("Delta must be non-negative.")
    quota = TenantQuota.objects.lock_for_tenant_key(tenant, key)
    if quota is None:
        return True
    if quota.used + delta > quota.limit:
        raise QuotaExceeded(details={"key": key, "used": quota.used, "limit": quota.limit, "requested": delta})
    quota.used = quota.used + delta
    quota.save(update_fields=["used", "updated_at"])
    return True


@transaction.atomic
def decrement_quota(*, tenant, key, delta=1):
    if tenant is None or not key:
        return False
    if delta < 0:
        raise BusinessRuleViolation("Delta must be non-negative.")
    quota = TenantQuota.objects.lock_for_tenant_key(tenant, key)
    if quota is None:
        return False
    quota.used = max(0, quota.used - delta)
    quota.save(update_fields=["used", "updated_at"])
    return True