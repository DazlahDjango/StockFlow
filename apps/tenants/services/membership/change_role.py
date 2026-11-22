from django.db import transaction

from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import MembershipStatus
from apps.tenants.exceptions import LastOwnerRemovalForbidden, MembershipNotFound
from apps.tenants.models import TenantMembership


@transaction.atomic
def change_role(*, actor, tenant, membership, new_role):
    if tenant is None or membership is None:
        raise BusinessRuleViolation("Tenant and membership are required.")
    if new_role not in UserRole.values:
        raise BusinessRuleViolation("Unknown role.", details={"role": new_role})
    assert_tenant_admin(actor, tenant)
    locked = TenantMembership.objects.select_for_update().filter(pk=membership.pk, tenant=tenant).first()
    if locked is None:
        raise MembershipNotFound()
    if locked.role == new_role:
        return locked
    _guard_last_owner(locked, new_role)
    before = {"role": locked.role}
    locked.role = new_role
    locked.updated_by = actor
    locked.save(update_fields=["role", "updated_by", "updated_at"])
    record_audit(action=AuditAction.UPDATE, target=locked, before=before, after={"role": new_role}, actor=actor, tenant=tenant, tenant_required=True)
    return locked


def _guard_last_owner(membership, new_role):
    if membership.role != UserRole.BUSINESS_OWNER:
        return
    if new_role == UserRole.BUSINESS_OWNER:
        return
    other_owners = TenantMembership.objects.for_tenant(membership.tenant).owners().exclude(pk=membership.pk).exists()
    if not other_owners:
        raise LastOwnerRemovalForbidden()