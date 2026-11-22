from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import DEFAULT_CURRENCY, DEFAULT_TIMEZONE
from apps.tenants.models import TenantSettings


_EDITABLE_FIELDS = frozenset({
    "allow_negative_stock",
    "require_po_approval",
    "require_stock_adjustment_reason",
    "default_warehouse_code",
    "po_approval_threshold",
    "timezone",
    "currency",
    "locale",
})


@transaction.atomic
def update_settings(*, actor, tenant, **changes):
    if tenant is None:
        raise BusinessRuleViolation("Tenant is required.")
    assert_tenant_admin(actor, tenant)
    unknown = set(changes) - _EDITABLE_FIELDS
    if unknown:
        raise BusinessRuleViolation("Unknown or non-editable settings field.", details={"fields": sorted(unknown)})
    settings_row = TenantSettings.objects.select_for_update().filter(tenant=tenant).first()
    if settings_row is None:
        raise BusinessRuleViolation("Tenant settings not initialized.")
    before = {field: getattr(settings_row, field) for field in changes}
    changed = {k: v for k, v in changes.items() if getattr(settings_row, k) != v}
    if not changed:
        return settings_row
    for field, value in changed.items():
        setattr(settings_row, field, value)
    settings_row.updated_by = actor
    settings_row.save(update_fields=[*changed.keys(), "updated_by", "updated_at"])
    record_audit(action=AuditAction.UPDATE, target=settings_row, before={k: before[k] for k in changed}, after=changed, actor=actor, tenant=tenant, tenant_required=True)
    return settings_row


@transaction.atomic
def reset_settings(*, actor, tenant, fields=None):
    if tenant is None:
        raise BusinessRuleViolation("Tenant is required.")
    assert_tenant_admin(actor, tenant)
    settings_row = TenantSettings.objects.select_for_update().filter(tenant=tenant).first()
    if settings_row is None:
        raise BusinessRuleViolation("Tenant settings not initialized.")
    defaults = _build_defaults(tenant)
    targets = fields if fields is not None else list(_EDITABLE_FIELDS)
    unknown = set(targets) - _EDITABLE_FIELDS
    if unknown:
        raise BusinessRuleViolation("Unknown or non-editable settings field.", details={"fields": sorted(unknown)})
    before = {field: getattr(settings_row, field) for field in targets}
    after = {}
    for field in targets:
        if field not in defaults:
            continue
        setattr(settings_row, field, defaults[field])
        after[field] = defaults[field]
    if not after:
        return settings_row
    settings_row.updated_by = actor
    settings_row.save(update_fields=[*after.keys(), "updated_by", "updated_at"])
    record_audit(action=AuditAction.UPDATE, target=settings_row, before=before, after=after, actor=actor, tenant=tenant, tenant_required=True)
    return settings_row


def _build_defaults(tenant):
    return {
        "allow_negative_stock": False,
        "require_po_approval": True,
        "require_stock_adjustment_reason": True,
        "default_warehouse_code": "",
        "po_approval_threshold": None,
        "timezone": tenant.timezone or DEFAULT_TIMEZONE,
        "currency": tenant.currency or DEFAULT_CURRENCY,
        "locale": "en",
    }