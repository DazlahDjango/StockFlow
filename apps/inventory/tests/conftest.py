import pytest


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="inv-owner@test.local", username="inv_owner", password="test-pass-123")

@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="inv-test", name="Inventory Test Tenant")

@pytest.fixture
def other_tenant(db):
    from apps.tenants.services import create_tenant
    from apps.accounts.models import User
    user = User.objects.create_user(email="inv-other@test.local", username="inv_other", password="test-pass-123")
    return create_tenant(actor=user, slug="inv-other", name="Inventory Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.inventory.access.policies import INVENTORY_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in INVENTORY_POLICIES for perm in policy.required_permissions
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
def product(tenant):
    from apps.catalog.models import Product
    return Product.objects.create(tenant=tenant, name="Inv Product", sku="INV-SKU-1", slug="inv-product")

@pytest.fixture
def warehouse(tenant):
    from apps.warehouse.models import Warehouse
    return Warehouse.objects.create(tenant=tenant, name="Main WH", code="WH1", slug="wh1")

@pytest.fixture
def warehouse_b(tenant):
    from apps.warehouse.models import Warehouse
    return Warehouse.objects.create(tenant=tenant, name="Secondary WH", code="WH2", slug="wh2")


@pytest.fixture
def api_client():
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def auth_client(api_client, owner_user, tenant):
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService

    owner_user.status = UserStatus.ACTIVE
    owner_user.is_active = True
    owner_user.is_email_verified = True
    owner_user.save(update_fields=["status", "is_active", "is_email_verified"])

    session = SessionService.create_session(user=owner_user, tenant=tenant)
    tokens = JWTService.issue_tokens(user=owner_user, tenant=tenant, session=session)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return api_client


@pytest.fixture
def tenant_url(tenant):
    return f"/api/t/{tenant.slug}/inventory/"