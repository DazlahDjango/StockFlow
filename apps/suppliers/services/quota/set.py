# apps/suppliers/services/quota/set.py

from django.db import transaction

from apps.suppliers.constants import SupplierAuditAction
from apps.suppliers.exceptions import SupplierQuotaExceededError
from apps.suppliers.models import SupplierQuota
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.permissions import assert_can_manage_quotas
from apps.suppliers.services.quota.validate import (
    validate_quota_key,
    validate_quota_limit,
    validate_quota_usage,
)

__all__ = [
    "decrement_usage",
    "ensure_default_quotas",
    "enforce_capacity",
    "increment_usage",
    "reset_usage",
    "set_quota_limit",
    "set_quota_usage",
]


@transaction.atomic
def set_quota_limit(*, context, key, limit, request=None, metadata=None):
    assert_can_manage_quotas(context)
    value = validate_quota_limit(key=key, limit=limit)
    quota = SupplierQuota.objects.set_limit(context.tenant, key, value, actor=getattr(context.actor, "user", None))
    SupplierAudit.record_quota(
        quota=quota,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        metadata={**(metadata or {}), "key": key, "limit": value},
        request=request or context.request,
    )
    return quota


@transaction.atomic
def set_quota_usage(*, context, key, used, request=None, metadata=None):
    assert_can_manage_quotas(context)
    value = validate_quota_usage(key=key, used=used)
    quota = SupplierQuota.objects.for_tenant(context.tenant).for_key(key).first()
    if quota is None:
        quota = SupplierQuota.objects.create(
            tenant=context.tenant,
            key=key,
            limit=SupplierQuota.objects.get_limit(context.tenant, key) or 0,
            used=value,
            created_by=getattr(context.actor, "user", None),
            updated_by=getattr(context.actor, "user", None),
        )
    else:
        quota.used = value
        quota.updated_by = getattr(context.actor, "user", None)
        quota.save(update_fields=["used", "updated_by", "updated_at"])
    SupplierAudit.record_quota(
        quota=quota,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        metadata={**(metadata or {}), "key": key, "used": value},
        request=request or context.request,
    )
    return quota


@transaction.atomic
def increment_usage(*, context, key, amount=1, request=None, metadata=None):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    quota = SupplierQuota.objects.increment_usage(context.tenant, key, int(amount))
    SupplierAudit.record_quota(
        quota=quota,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.UPDATED,
        metadata={**(metadata or {}), "key": key, "amount": int(amount), "operation": "increment"},
        request=request or context.request,
    )
    return quota


@transaction.atomic
def decrement_usage(*, context, key, amount=1, request=None, metadata=None):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    quota = SupplierQuota.objects.decrement_usage(context.tenant, key, int(amount))
    if quota is not None:
        SupplierAudit.record_quota(
            quota=quota,
            actor=getattr(context.actor, "user", None),
            tenant=context.tenant,
            event_code=SupplierAuditAction.UPDATED,
            metadata={**(metadata or {}), "key": key, "amount": int(amount), "operation": "decrement"},
            request=request or context.request,
        )
    return quota


@transaction.atomic
def reset_usage(*, context, key, request=None, metadata=None):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    return set_quota_usage(context=context, key=key, used=0, request=request, metadata={**(metadata or {}), "reset": True})


@transaction.atomic
def enforce_capacity(*, context, key, increment=1):
    assert_can_manage_quotas(context)
    validate_quota_key(key)
    if not SupplierQuota.objects.has_capacity(context.tenant, key, increment=int(increment)):
        raise SupplierQuotaExceededError(details={"key": key, "increment": int(increment)})
    return True


@transaction.atomic
def ensure_default_quotas(*, context, request=None, metadata=None):
    assert_can_manage_quotas(context)
    created = SupplierQuota.objects.ensure_defaults(context.tenant, actor=getattr(context.actor, "user", None))
    for quota in created:
        SupplierAudit.record_quota(
            quota=quota,
            actor=getattr(context.actor, "user", None),
            tenant=context.tenant,
            event_code=SupplierAuditAction.CREATED,
            metadata={**(metadata or {}), "initialised": True},
            request=request or context.request,
        )
    return created