from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_same_tenant, assert_tenant_admin
from apps.tenants.constants import DomainStatus
from apps.tenants.exceptions import DomainVerificationFailed
from apps.tenants.models import TenantDomain


def verify_domain(*, actor, tenant, domain, verification_token):
    if tenant is None or domain is None or not verification_token:
        raise BusinessRuleViolation("Tenant, domain and verification token are required.")
    locked = TenantDomain.objects.select_for_update().filter(pk=domain.pk, tenant=tenant).first()
    if locked is None:
        raise BusinessRuleViolation("Domain does not belong to the tenant.")
    assert_same_tenant(locked, tenant)
    assert_tenant_admin(actor, tenant)

    if locked.status == DomainStatus.VERIFIED:
        return locked

    if locked.verification_token != verification_token:
        _mark_failed_and_audit(locked, actor, tenant)
        raise DomainVerificationFailed(details={"hostname": locked.hostname})

    return _mark_verified_and_audit(locked, actor, tenant)


@transaction.atomic
def _mark_failed_and_audit(domain, actor, tenant):
    locked = TenantDomain.objects.select_for_update().get(pk=domain.pk)
    before = {"status": locked.status}
    locked.mark_failed()
    record_audit(
        action=AuditAction.UPDATE,
        target=locked,
        before=before,
        after={"status": locked.status},
        actor=actor,
        tenant=tenant,
        tenant_required=True,
    )
    return locked


@transaction.atomic
def _mark_verified_and_audit(domain, actor, tenant):
    locked = TenantDomain.objects.select_for_update().get(pk=domain.pk)
    before = {"status": locked.status}
    locked.mark_verified()
    record_audit(
        action=AuditAction.UPDATE,
        target=locked,
        before=before,
        after={"status": locked.status},
        actor=actor,
        tenant=tenant,
        tenant_required=True,
    )
    return locked