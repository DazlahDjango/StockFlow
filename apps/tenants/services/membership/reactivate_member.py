from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import MembershipStatus
from apps.tenants.exceptions import MembershipNotFound
from apps.tenants.models import TenantMembership


@transaction.atomic
def reactivate_member(*, actor, tenant, membership):
    if tenant is None or membership is None:
        raise BusinessRuleViolation("Tenant and membership are required.")
    assert_tenant_admin(actor, tenant)
    locked = TenantMembership.objects.select_for_update().filter(pk=membership.pk, tenant=tenant).first()
    if locked is None:
        raise MembershipNotFound()
    if locked.status == MembershipStatus.ACTIVE and locked.is_active:
        return locked
    if locked.status == MembershipStatus.REMOVED:
        raise BusinessRuleViolation("Removed memberships cannot be reactivated. Invite the member again.", details={"status": locked.status})
    before = {"status": locked.status, "is_active": locked.is_active}
    locked.reactivate(by=actor)
    record_audit(action=AuditAction.UPDATE, target=locked, before=before, after={"status": locked.status, "is_active": locked.is_active}, actor=actor, tenant=tenant, tenant_required=True)
    return locked