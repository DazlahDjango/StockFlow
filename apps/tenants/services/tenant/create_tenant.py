from django.db import transaction

from apps.common.constants import AuditAction, UserRole
from apps.common.services.audit import record_audit
from apps.tenants.constants import MembershipStatus, TenantStatus, DEFAULT_QUOTAS
from apps.tenants.exceptions import TenantSlugTaken
from apps.tenants.models import Tenant, TenantMembership, TenantSettings, TenantQuota
from apps.tenants.validators import validate_tenant_slug


@transaction.atomic
def create_tenant(*, actor, slug, name, owner=None, **extra):
    validate_tenant_slug(slug)
    owner = owner or actor
    if Tenant.objects.slug_exists(slug):
        raise TenantSlugTaken(details={"slug": slug})
    tenant = Tenant.objects.create_tenant(slug=slug, name=name, owner=owner, status=TenantStatus.ACTIVE, created_by=actor, updated_by=actor, **extra)
    TenantSettings.objects.create(tenant=tenant, currency=tenant.currency, timezone=tenant.timezone, created_by=actor, updated_by=actor)
    TenantQuota.objects.bulk_create([
        TenantQuota(tenant=tenant, key=k, limit=v, created_by=actor, updated_by=actor)
        for k, v in DEFAULT_QUOTAS.items()
    ])
    membership = TenantMembership.objects.create_membership(tenant=tenant, user=owner, role=UserRole.BUSINESS_OWNER, status=MembershipStatus.ACTIVE, is_active=True, created_by=actor, updated_by=actor)
    record_audit(action=AuditAction.CREATE, target=tenant, after=tenant, actor=actor, tenant=tenant, tenant_required=True)
    record_audit(action=AuditAction.CREATE, target=membership, after=membership, actor=actor, tenant=tenant, tenant_required=True)
    return tenant