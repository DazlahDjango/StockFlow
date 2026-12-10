import pytest

from apps.common.constants import AuditAction
from apps.common.exceptions import BusinessRuleViolation, PermissionDeniedError
from apps.common.models import AuditEvent
from apps.tenants.access.isolation import CrossTenantWriteForbidden
from apps.tenants.constants import DomainStatus
from apps.tenants.exceptions import DomainAlreadyExists, DomainVerificationFailed, DomainNotFound
from apps.tenants.models import TenantDomain
from apps.tenants.services import add_domain, remove_domain, verify_domain


@pytest.mark.django_db
def test_add_domain_happy_path(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="acme.example.com")
    assert domain.hostname == "acme.example.com"
    assert domain.status == DomainStatus.PENDING
    assert domain.is_primary is False
    assert len(domain.verification_token) >= 16
    assert AuditEvent.objects.filter(target_type="tenants.tenantdomain", action=AuditAction.CREATE).exists()


@pytest.mark.django_db
def test_add_domain_normalizes_hostname(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="  ACME.Example.COM.  ")
    assert domain.hostname == "acme.example.com"


@pytest.mark.django_db
def test_add_domain_duplicate_rejected(tenant, other_tenant, owner_user, other_user):
    add_domain(actor=owner_user, tenant=tenant, hostname="dup.example.com")
    with pytest.raises(DomainAlreadyExists):
        add_domain(actor=other_user, tenant=other_tenant, hostname="dup.example.com")


@pytest.mark.django_db
def test_add_domain_primary_demotes_existing(tenant, owner_user):
    first = add_domain(actor=owner_user, tenant=tenant, hostname="first.example.com", is_primary=True)
    second = add_domain(actor=owner_user, tenant=tenant, hostname="second.example.com", is_primary=True)
    first.refresh_from_db()
    assert first.is_primary is False
    assert second.is_primary is True


@pytest.mark.django_db
def test_add_domain_requires_admin(tenant, other_user):
    with pytest.raises(PermissionDeniedError):
        add_domain(actor=other_user, tenant=tenant, hostname="nope.example.com")


@pytest.mark.django_db
def test_verify_domain_happy_path(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="verify.example.com")
    result = verify_domain(actor=owner_user, tenant=tenant, domain=domain, verification_token=domain.verification_token)
    assert result.status == DomainStatus.VERIFIED
    assert result.verified_at is not None


@pytest.mark.django_db
def test_verify_domain_wrong_token_marks_failed(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="fail.example.com")
    with pytest.raises(DomainVerificationFailed):
        verify_domain(actor=owner_user, tenant=tenant, domain=domain, verification_token="wrong-token")
    domain.refresh_from_db()
    assert domain.status == DomainStatus.FAILED


@pytest.mark.django_db
def test_verify_domain_idempotent_on_verified(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="idem.example.com")
    verify_domain(actor=owner_user, tenant=tenant, domain=domain, verification_token=domain.verification_token)
    result = verify_domain(actor=owner_user, tenant=tenant, domain=domain, verification_token=domain.verification_token)
    assert result.status == DomainStatus.VERIFIED


@pytest.mark.django_db
def test_verify_domain_cross_tenant_rejected(tenant, other_tenant, owner_user, other_user):
    foreign_domain = add_domain(actor=other_user, tenant=other_tenant, hostname="foreign.example.com")
    with pytest.raises((BusinessRuleViolation, CrossTenantWriteForbidden, PermissionDeniedError)):
        verify_domain(actor=owner_user, tenant=tenant, domain=foreign_domain, verification_token=foreign_domain.verification_token)


@pytest.mark.django_db
def test_remove_domain_happy_path(tenant, owner_user):
    domain = add_domain(actor=owner_user, tenant=tenant, hostname="remove.example.com")
    domain_pk = domain.pk
    remove_domain(actor=owner_user, tenant=tenant, domain=domain)
    assert TenantDomain.objects.filter(pk=domain_pk).exists() is False
    assert AuditEvent.objects.filter(target_type="tenants.tenantdomain", target_id=str(domain_pk), action=AuditAction.DELETE).exists()


@pytest.mark.django_db
def test_remove_domain_cross_tenant_returns_none(tenant, other_tenant, owner_user, other_user):
    foreign_domain = add_domain(actor=other_user, tenant=other_tenant, hostname="foreign-remove.example.com")
    result = remove_domain(actor=owner_user, tenant=tenant, domain=foreign_domain)
    assert result is None
    assert TenantDomain.objects.filter(pk=foreign_domain.pk).exists() is True