from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import TenantStatus
from apps.tenants.models import Tenant


@transaction.atomic
def activate_tenant(*, actor, tenant):
    if tenant is None:
        raise BusinessRuleViolation("Tenant is required.")
    locked = Tenant.objects.select_for_update().get(pk=tenant.pk)
    assert_tenant_admin(actor, locked)
    if locked.status == TenantStatus.ACTIVE:
        return locked
    if locked.status == TenantStatus.ARCHIVED:
        raise BusinessRuleViolation("Archived tenants cannot be reactivated.", details={"status": locked.status})
    before = {"status": locked.status}
    locked.activate(by=actor)
    record_audit(action=AuditAction.UPDATE, target=locked, before=before, after={"status": locked.status}, actor=actor, tenant=locked, tenant_required=True)
    return locked