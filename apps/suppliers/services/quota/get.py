# apps/suppliers/services/quota/get.py

from apps.suppliers.models import SupplierQuota
from apps.suppliers.services.permissions import assert_can_manage_quotas
from apps.suppliers.services.quota.validate import validate_quota_key

__all__ = [
    "get_all_quotas",
    "get_quota",
    "get_quota_snapshot",
    "has_capacity",
]


def get_quota(*, context, key):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    quota = SupplierQuota.objects.for_tenant(context.tenant).active().for_key(key).first()
    if quota is None:
        return {"key": key, "limit": SupplierQuota.objects.get_limit(context.tenant, key), "used": 0, "remaining": None, "is_exceeded": False}
    return {"key": quota.key, "limit": quota.limit, "used": quota.used, "remaining": quota.remaining, "is_exceeded": quota.is_exceeded}


def get_all_quotas(*, context):
    assert_can_manage_quotas(context)
    return list(SupplierQuota.objects.for_tenant(context.tenant).active().ordered())


def get_quota_snapshot(*, context):
    assert_can_manage_quotas(context)
    entries = []
    for quota in SupplierQuota.objects.for_tenant(context.tenant).active().ordered():
        entries.append({"key": quota.key, "limit": quota.limit, "used": quota.used, "remaining": quota.remaining, "is_exceeded": quota.is_exceeded})
    return entries


def has_capacity(*, context, key, increment=1):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    return SupplierQuota.objects.has_capacity(context.tenant, key, increment=int(increment))