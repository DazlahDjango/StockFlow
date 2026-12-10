# apps/sales/tests/isolation/conftest.py

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def tenant_a(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="iso-a@test.local", username="iso_a", password="pw-123")
    return create_tenant(actor=owner, slug="iso-a", name="Iso Tenant A")


@pytest.fixture
def tenant_b(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="iso-b@test.local", username="iso_b", password="pw-123")
    return create_tenant(actor=owner, slug="iso-b", name="Iso Tenant B")


@pytest.fixture
def owner_a(tenant_a):
    return tenant_a.owner


@pytest.fixture
def owner_b(tenant_b):
    return tenant_b.owner


@pytest.fixture
def actor_a(tenant_a, owner_a):
    from apps.sales.access.actor import SalesActor
    from apps.sales.access.policies import SALES_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner_a, tenant_a)
    permission_codes = frozenset(perm for policy in SALES_POLICIES for perm in policy.required_permissions)
    return SalesActor(
        user_id=str(owner_a.pk),
        tenant_id=str(tenant_a.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner_a.email,
        user_type=owner_a.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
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
def actor_b(tenant_b, owner_b):
    from apps.sales.access.actor import SalesActor
    from apps.sales.access.policies import SALES_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner_b, tenant_b)
    permission_codes = frozenset(perm for policy in SALES_POLICIES for perm in policy.required_permissions)
    return SalesActor(
        user_id=str(owner_b.pk),
        tenant_id=str(tenant_b.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner_b.email,
        user_type=owner_b.user_type,
        role_codes=frozenset([membership.role]) if membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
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
def warehouse_a(tenant_a, owner_a):
    from apps.warehouse.constants import WarehouseStatus
    from apps.warehouse.models import Warehouse, WarehouseSettings
    w = Warehouse.objects.create(
        tenant=tenant_a,
        code="WH-ISO-A-0001",
        slug="iso-a-warehouse",
        name="Iso A Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=owner_a,
        updated_by=owner_a,
    )
    WarehouseSettings.objects.create(tenant=tenant_a, warehouse=w, created_by=owner_a, updated_by=owner_a)
    return w


@pytest.fixture
def warehouse_b(tenant_b, owner_b):
    from apps.warehouse.constants import WarehouseStatus
    from apps.warehouse.models import Warehouse, WarehouseSettings
    w = Warehouse.objects.create(
        tenant=tenant_b,
        code="WH-ISO-B-0001",
        slug="iso-b-warehouse",
        name="Iso B Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=owner_b,
        updated_by=owner_b,
    )
    WarehouseSettings.objects.create(tenant=tenant_b, warehouse=w, created_by=owner_b, updated_by=owner_b)
    return w


@pytest.fixture
def customer_a(tenant_a):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=tenant_a)


@pytest.fixture
def customer_b(tenant_b):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=tenant_b)


@pytest.fixture
def order_a(tenant_a, owner_a, warehouse_a, customer_a):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    return SalesOrderFactory(tenant=tenant_a, warehouse=warehouse_a, customer=customer_a, created_by=owner_a, updated_by=owner_a)


@pytest.fixture
def order_b(tenant_b, owner_b, warehouse_b, customer_b):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    return SalesOrderFactory(tenant=tenant_b, warehouse=warehouse_b, customer=customer_b, created_by=owner_b, updated_by=owner_b)


@pytest.fixture
def reservation_a(tenant_a, order_a):
    from apps.sales.tests.factories.reservation import ReservationFactory
    return ReservationFactory(order=order_a)


@pytest.fixture
def reservation_b(tenant_b, order_b):
    from apps.sales.tests.factories.reservation import ReservationFactory
    return ReservationFactory(order=order_b)


@pytest.fixture
def fulfilment_a(tenant_a, order_a):
    from apps.sales.tests.factories.fulfilment import FulfilmentFactory
    return FulfilmentFactory(order=order_a)


@pytest.fixture
def fulfilment_b(tenant_b, order_b):
    from apps.sales.tests.factories.fulfilment import FulfilmentFactory
    return FulfilmentFactory(order=order_b)


@pytest.fixture
def dispatch_a(tenant_a, order_a):
    from apps.sales.tests.factories.dispatch import DispatchFactory
    return DispatchFactory(order=order_a)


@pytest.fixture
def dispatch_b(tenant_b, order_b):
    from apps.sales.tests.factories.dispatch import DispatchFactory
    return DispatchFactory(order=order_b)


@pytest.fixture
def return_a(tenant_a, order_a):
    from apps.sales.constants import ReturnReason
    from apps.sales.tests.factories.return_order import ReturnOrderFactory
    return ReturnOrderFactory(order=order_a, reason=ReturnReason.DAMAGED)


@pytest.fixture
def return_b(tenant_b, order_b):
    from apps.sales.constants import ReturnReason
    from apps.sales.tests.factories.return_order import ReturnOrderFactory
    return ReturnOrderFactory(order=order_b, reason=ReturnReason.DAMAGED)


@pytest.fixture
def api_client_a(tenant_a, owner_a):
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService
    owner_a.status = UserStatus.ACTIVE
    owner_a.is_active = True
    owner_a.is_email_verified = True
    owner_a.save(update_fields=["status", "is_active", "is_email_verified"])
    session = SessionService.create_session(user=owner_a, tenant=tenant_a)
    tokens = JWTService.issue_tokens(user=owner_a, tenant=tenant_a, session=session)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


@pytest.fixture
def api_client_b(tenant_b, owner_b):
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService
    owner_b.status = UserStatus.ACTIVE
    owner_b.is_active = True
    owner_b.is_email_verified = True
    owner_b.save(update_fields=["status", "is_active", "is_email_verified"])
    session = SessionService.create_session(user=owner_b, tenant=tenant_b)
    tokens = JWTService.issue_tokens(user=owner_b, tenant=tenant_b, session=session)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


@pytest.fixture
def url_a(tenant_a):
    return f"/api/t/{tenant_a.slug}/sales"


@pytest.fixture
def url_b(tenant_b):
    return f"/api/t/{tenant_b.slug}/sales"