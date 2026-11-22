from django.db import transaction

from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_owner
from apps.tenants.constants import MembershipStatus
from apps.tenants.exceptions import MembershipNotFound, RoleChangeForbidden
from apps.tenants.models import Tenant, TenantMembership


@transaction.atomic
def transfer_ownership(*, actor, tenant, new_owner_membership):
    if tenant is None or new_owner_membership is None:
        raise BusinessRuleViolation("Tenant and new owner membership are required.")
    locked_tenant = Tenant.objects.select_for_update().get(pk=tenant.pk)
    assert_tenant_owner(actor, locked_tenant)
    target = TenantMembership.objects.select_for_update().filter(pk=new_owner_membership.pk, tenant=locked_tenant).first()
    if target is None:
        raise MembershipNotFound()
    if target.status != MembershipStatus.ACTIVE or not target.is_active:
        raise RoleChangeForbidden("The new owner must be an active member.", details={"membership_status": target.status})
    if target.user_id == locked_tenant.owner_id:
        return locked_tenant
    previous_owner_id = locked_tenant.owner_id
    locked_tenant.owner = target.user
    locked_tenant.updated_by = actor
    locked_tenant.save(update_fields=["owner", "updated_by", "updated_at"])
    target.role = UserRole.BUSINESS_OWNER
    target.updated_by = actor
    target.save(update_fields=["role", "updated_by", "updated_at"])
    previous_owner_membership = TenantMembership.objects.select_for_update().filter(tenant=locked_tenant, user_id=previous_owner_id).first()
    if previous_owner_membership is not None and previous_owner_membership.role == UserRole.BUSINESS_OWNER:
        previous_owner_membership.role = UserRole.OPERATIONS_MANAGER
        previous_owner_membership.updated_by = actor
        previous_owner_membership.save(update_fields=["role", "updated_by", "updated_at"])
    record_audit(action=AuditAction.UPDATE, target=locked_tenant, before={"owner_id": previous_owner_id}, after={"owner_id": locked_tenant.owner_id}, actor=actor, tenant=locked_tenant, tenant_required=True)
    return locked_tenant