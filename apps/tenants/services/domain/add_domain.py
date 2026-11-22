from django.db import transaction

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation
from apps.common.services.audit import record_audit
from apps.tenants.access.isolation import assert_tenant_admin
from apps.tenants.constants import DomainStatus
from apps.tenants.exceptions import DomainAlreadyExists
from apps.tenants.models import TenantDomain
from apps.tenants.utils import generate_domain_verification_token
from apps.tenants.validators import validate_hostname


@transaction.atomic
def add_domain(*, actor, tenant, hostname, is_primary=False):
    if tenant is None or not hostname:
        raise BusinessRuleViolation("Tenant and hostname are required.")
    assert_tenant_admin(actor, tenant)
    normalized = hostname.strip().lower().rstrip(".")
    if not normalized:
        raise BusinessRuleViolation("Hostname is required.", details={"hostname": hostname})
    validate_hostname(normalized)
    if TenantDomain.objects.hostname_exists(normalized):
        raise DomainAlreadyExists(details={"hostname": normalized})
    if is_primary:
        TenantDomain.objects.for_tenant(tenant).filter(is_primary=True).update(is_primary=False)
    domain = TenantDomain.objects.create(
        tenant=tenant,
        hostname=normalized,
        status=DomainStatus.PENDING,
        verification_token=generate_domain_verification_token(),
        is_primary=is_primary,
        created_by=actor,
        updated_by=actor,
    )
    record_audit(action=AuditAction.CREATE, target=domain, after=domain, actor=actor, tenant=tenant, tenant_required=True)
    return domain