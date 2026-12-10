# apps/suppliers/tests/conftest.py

import pytest

from apps.suppliers.constants import SupplierQuotaKey, SupplierSettingKey
from apps.suppliers.tests.factories import (
    SupplierAddressFactory,
    SupplierBankAccountFactory,
    SupplierCategoryFactory,
    SupplierContactFactory,
    SupplierDocumentFactory,
    SupplierFactory,
    SupplierNoteFactory,
    SupplierQuotaFactory,
    SupplierSettingFactory,
    TenantFactory,
    TenantMembershipFactory,
    UserFactory,
)

__all__ = [
    "owner_user",
    "other_user",
    "third_user",
    "tenant",
    "other_tenant",
    "two_tenants",
    "membership",
    "actor",
    "other_actor",
    "supplier",
    "other_supplier",
    "supplier_contact",
    "supplier_address",
    "supplier_document",
    "supplier_category",
    "supplier_bank_account",
    "supplier_note",
    "supplier_setting",
    "supplier_quota",
    "api_client_for",
]


@pytest.fixture
def owner_user(db):
    return UserFactory(email="supplier-owner@test.local", username="supplier_owner")


@pytest.fixture
def other_user(db):
    return UserFactory(email="supplier-other@test.local", username="supplier_other")


@pytest.fixture
def third_user(db):
    return UserFactory(email="supplier-third@test.local", username="supplier_third")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="supplier-test", name="Supplier Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="supplier-other", name="Supplier Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def membership(tenant, owner_user):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.resolve_for(owner_user, tenant)


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.suppliers.access.policies import SUPPLIER_POLICIES

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in SUPPLIER_POLICIES for perm in policy.required_permissions
    )
    return Actor(
        user_id=str(owner_user.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner_user.email,
        user_type=owner_user.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=owner_user.is_superuser,
    )


@pytest.fixture
def other_actor(other_tenant, other_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.suppliers.access.policies import SUPPLIER_POLICIES

    membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    permission_codes = frozenset(
        perm for policy in SUPPLIER_POLICIES for perm in policy.required_permissions
    )
    return Actor(
        user_id=str(other_user.pk),
        tenant_id=str(other_tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=other_user.email,
        user_type=other_user.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=other_user.is_superuser,
    )


@pytest.fixture
def supplier(tenant, owner_user):
    return SupplierFactory(tenant=tenant, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def other_supplier(other_tenant, other_user):
    return SupplierFactory(tenant=other_tenant, created_by=other_user, updated_by=other_user)


@pytest.fixture
def supplier_contact(supplier, owner_user):
    return SupplierContactFactory(supplier=supplier, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_address(supplier, owner_user):
    return SupplierAddressFactory(supplier=supplier, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_document(supplier, owner_user):
    return SupplierDocumentFactory(supplier=supplier, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_category(tenant, owner_user):
    return SupplierCategoryFactory(tenant=tenant, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_bank_account(supplier, owner_user):
    return SupplierBankAccountFactory(supplier=supplier, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_note(supplier, owner_user):
    return SupplierNoteFactory(supplier=supplier, created_by=owner_user, updated_by=owner_user)


@pytest.fixture
def supplier_setting(tenant, owner_user):
    return SupplierSettingFactory(
        tenant=tenant,
        key=SupplierSettingKey.REQUIRE_CODE,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def supplier_quota(tenant, owner_user):
    return SupplierQuotaFactory(
        tenant=tenant,
        key=SupplierQuotaKey.MAX_SUPPLIERS,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def api_client_for(tenant):
    from rest_framework.test import APIClient
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService

    def _build(user):
        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.is_email_verified = True
        user.save(update_fields=["status", "is_active", "is_email_verified"])

        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        return client

    return _build