from django.db import transaction

from apps.common.constants import AuditAction, UserRole
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import MembershipStatus
from apps.tenants.exceptions import LastOwnerRemovalForbidden, MembershipNotFound
from apps.tenants.models import TenantMembership


@transaction.atomic
def suspend_member(*, actor, tenant, membership):
    if tenant is None or membership is None:
        raise BusinessRuleViolation("Tenant and membership are required.")
    assert_tenant_admin(actor, tenant)
    locked = TenantMembership.objects.select_for_update().filter(pk=membership.pk, tenant=tenant).first()
    if locked is None:
        raise MembershipNotFound()
    if locked.status == MembershipStatus.SUSPENDED:
        return locked
    if locked.role == UserRole.BUSINESS_OWNER:
        other_owners = TenantMembership.objects.for_tenant(tenant).owners().exclude(pk=locked.pk).exists()
        if not other_owners:
            raise LastOwnerRemovalForbidden()
    before = {"status": locked.status, "is_active": locked.is_active}
    locked.suspend(by=actor)
    record_audit(action=AuditAction.UPDATE, target=locked, before=before, after={"status": locked.status, "is_active": locked.is_active}, actor=actor, tenant=tenant, tenant_required=True)
    return locked