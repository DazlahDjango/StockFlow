# apps/sales/tests/conftest.py

import pytest


@pytest.fixture
def sales_tenant(db):
    from apps.tenants.services import create_tenant
    from apps.accounts.models import User
    owner = User.objects.create_user(email="sales-owner@test.local", username="sales_owner", password="test-pass-123")
    return create_tenant(actor=owner, slug="sales-test", name="Sales Test Tenant")


@pytest.fixture
def other_sales_tenant(db):
    from apps.tenants.services import create_tenant
    from apps.accounts.models import User
    owner = User.objects.create_user(email="sales-other-owner@test.local", username="sales_other_owner", password="test-pass-123")
    return create_tenant(actor=owner, slug="sales-other", name="Sales Other Tenant")


@pytest.fixture
def sales_owner(sales_tenant):
    return sales_tenant.owner


@pytest.fixture
def other_sales_owner(other_sales_tenant):
    return other_sales_tenant.owner


@pytest.fixture
def sales_actor(sales_tenant, sales_owner):
    from apps.sales.access.actor import SalesActor
    from apps.tenants.models import TenantMembership
    from apps.sales.access.policies import SALES_POLICIES

    membership = TenantMembership.objects.resolve_for(sales_owner, sales_tenant)
    permission_codes = frozenset(
        perm for policy in SALES_POLICIES for perm in policy.required_permissions
    )
    return SalesActor(
        user_id=str(sales_owner.pk),
        tenant_id=str(sales_tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=sales_owner.email,
        user_type=sales_owner.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=sales_owner.is_superuser,
        warehouse_ids=frozenset(),
        sales_policy_snapshot={},
        can_override_price=True,
        can_override_discount=True,
        max_discount_percent=100.0,
        can_approve_orders=True,
        can_cancel_orders=True,
        can_approve_returns=True,
        can_write_off_returns=True,
        can_view_reports=True,
        can_export=True,
    )


@pytest.fixture
def other_sales_actor(other_sales_tenant, other_sales_owner):
    from apps.sales.access.actor import SalesActor
    from apps.tenants.models import TenantMembership
    from apps.sales.access.policies import SALES_POLICIES

    membership = TenantMembership.objects.resolve_for(other_sales_owner, other_sales_tenant)
    permission_codes = frozenset(
        perm for policy in SALES_POLICIES for perm in policy.required_permissions
    )
    return SalesActor(
        user_id=str(other_sales_owner.pk),
        tenant_id=str(other_sales_tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=other_sales_owner.email,
        user_type=other_sales_owner.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
        is_superuser=other_sales_owner.is_superuser,
        warehouse_ids=frozenset(),
        sales_policy_snapshot={},
        can_override_price=True,
        can_override_discount=True,
        max_discount_percent=100.0,
        can_approve_orders=True,
        can_cancel_orders=True,
        can_approve_returns=True,
        can_write_off_returns=True,
        can_view_reports=True,
        can_export=True,
    )


@pytest.fixture
def sales_warehouse(sales_tenant, sales_owner):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=sales_tenant,
        code="WH-SLS-0001",
        slug="sales-main-warehouse",
        name="Sales Main Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=sales_owner,
        updated_by=sales_owner,
    )
    WarehouseSettings.objects.create(tenant=sales_tenant, warehouse=w, created_by=sales_owner, updated_by=sales_owner)
    return w


@pytest.fixture
def other_sales_warehouse(other_sales_tenant, other_sales_owner):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=other_sales_tenant,
        code="WH-SLS-0002",
        slug="sales-other-warehouse",
        name="Sales Other Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=other_sales_owner,
        updated_by=other_sales_owner,
    )
    WarehouseSettings.objects.create(tenant=other_sales_tenant, warehouse=w, created_by=other_sales_owner, updated_by=other_sales_owner)
    return w


@pytest.fixture
def sales_customer(sales_tenant):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=sales_tenant)


@pytest.fixture
def other_sales_customer(other_sales_tenant):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=other_sales_tenant)


@pytest.fixture
def sales_order(sales_tenant, sales_owner, sales_warehouse, sales_customer):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    return SalesOrderFactory(
        tenant=sales_tenant,
        warehouse=sales_warehouse,
        customer=sales_customer,
        created_by=sales_owner,
        updated_by=sales_owner,
    )


@pytest.fixture
def other_sales_order(other_sales_tenant, other_sales_owner, other_sales_warehouse, other_sales_customer):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    return SalesOrderFactory(
        tenant=other_sales_tenant,
        warehouse=other_sales_warehouse,
        customer=other_sales_customer,
        created_by=other_sales_owner,
        updated_by=other_sales_owner,
    )


@pytest.fixture
def sales_api_client(sales_tenant):
    from rest_framework.test import APIClient

    def _build(user):
        from apps.accounts.constants import UserStatus
        from apps.accounts.services.auth.jwt import JWTService
        from apps.accounts.services.auth.session import SessionService

        user.status = UserStatus.ACTIVE
        user.is_active = True
        user.is_email_verified = True
        user.save(update_fields=["status", "is_active", "is_email_verified"])

        session = SessionService.create_session(user=user, tenant=sales_tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=sales_tenant, session=session)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        return client

    return _build


@pytest.fixture
def sales_api_owner_client(sales_tenant, sales_owner, sales_api_client):
    return sales_api_client(sales_owner)


@pytest.fixture
def sales_tenant_url(sales_tenant):
    return f"/api/t/{sales_tenant.slug}/sales"