from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import InvitationStatus
from apps.tenants.exceptions import InvitationNotFound
from apps.tenants.models import TenantInvitation


@transaction.atomic
def revoke_invite(*, actor, tenant, invitation):
    if tenant is None or invitation is None:
        raise BusinessRuleViolation("Tenant and invitation are required.")
    assert_tenant_admin(actor, tenant)
    locked = TenantInvitation.objects.select_for_update().filter(pk=invitation.pk, tenant=tenant).first()
    if locked is None:
        raise InvitationNotFound()
    if locked.status != InvitationStatus.PENDING:
        return locked
    locked.revoke(by=actor)
    record_audit(action=AuditAction.UPDATE, target=locked, after={"status": locked.status}, actor=actor, tenant=tenant, tenant_required=True)
    return locked