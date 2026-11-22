from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_same_tenant, assert_tenant_admin
from apps.tenants.models import TenantDomain


@transaction.atomic
def remove_domain(*, actor, tenant, domain):
    if tenant is None or domain is None:
        raise BusinessRuleViolation("Tenant and domain are required.")
    locked = TenantDomain.objects.select_for_update().filter(pk=domain.pk, tenant=tenant).first()
    if locked is None:
        return None
    assert_same_tenant(locked, tenant)
    assert_tenant_admin(actor, tenant)
    snapshot = {"hostname": locked.hostname, "status": locked.status, "is_primary": locked.is_primary}
    locked.delete()
    record_audit(action=AuditAction.DELETE, target=None, target_type="tenants.tenantdomain", target_id=str(domain.pk), before=snapshot, actor=actor, tenant=tenant, tenant_required=True)
    return None