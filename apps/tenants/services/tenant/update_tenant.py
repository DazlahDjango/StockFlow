from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin


_EDITABLE_FIELDS = frozenset({
    "name",
    "legal_name",
    "contact_email",
    "contact_phone",
    "country",
    "currency",
    "timezone",
})


@transaction.atomic
def update_tenant(*, actor, tenant, **changes):
    if tenant is None:
        raise BusinessRuleViolation("Tenant is required.")
    from apps.tenants.models import Tenant
    locked = Tenant.objects.select_for_update().get(pk=tenant.pk)
    assert_tenant_admin(actor, locked)
    unknown = set(changes) - _EDITABLE_FIELDS
    if unknown:
        raise BusinessRuleViolation("Unknown or non-editable tenant field.", details={"fields": sorted(unknown)})
    if not changes:
        return locked
    before = {field: getattr(locked, field) for field in changes}
    changed = {k: v for k, v in changes.items() if getattr(locked, k) != v}
    if not changed:
        return locked
    for field, value in changed.items():
        setattr(locked, field, value)
    locked.updated_by = actor
    locked.save(update_fields=[*changed.keys(), "updated_by", "updated_at"])
    record_audit(action=AuditAction.UPDATE, target=locked, before={k: before[k] for k in changed}, after=changed, actor=actor, tenant=locked, tenant_required=True)
    return locked