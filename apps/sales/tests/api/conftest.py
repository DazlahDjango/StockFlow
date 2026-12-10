# apps/sales/tests/api/conftest.py

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="api-owner@test.local", username="api_owner", password="pw-123")
    return create_tenant(actor=owner, slug="api-tenant", name="API Tenant")


@pytest.fixture
def other_tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="api-other@test.local", username="api_other", password="pw-123")
    return create_tenant(actor=owner, slug="api-other", name="API Other")


@pytest.fixture
def owner(tenant):
    return tenant.owner


@pytest.fixture
def warehouse(tenant, owner):
    from apps.warehouse.constants import WarehouseStatus
    from apps.warehouse.models import Warehouse, WarehouseSettings
    w = Warehouse.objects.create(
        tenant=tenant, code="WH-API-0001", slug="api-warehouse",
        name="API Warehouse", status=WarehouseStatus.ACTIVE,
        created_by=owner, updated_by=owner,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner, updated_by=owner)
    return w


@pytest.fixture
def product(tenant):
    from apps.catalog.tests.factories import ProductFactory
    return ProductFactory(tenant=tenant)


@pytest.fixture
def api_client(tenant, owner):
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService
    owner.status = UserStatus.ACTIVE
    owner.is_active = True
    owner.is_email_verified = True
    owner.save(update_fields=["status", "is_active", "is_email_verified"])
    session = SessionService.create_session(user=owner, tenant=tenant)
    tokens = JWTService.issue_tokens(user=owner, tenant=tenant, session=session)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


@pytest.fixture
def url(tenant):
    return f"/api/t/{tenant.slug}/sales"


@pytest.fixture
def actor(tenant, owner):
    from apps.sales.access.actor import SalesActor
    from apps.sales.access.policies import SALES_POLICIES
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner, tenant)
    permission_codes = frozenset(perm for policy in SALES_POLICIES for perm in policy.required_permissions)
    return SalesActor(
        user_id=str(owner.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner.email,
        user_type=owner.user_type,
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
def scoped_actor(tenant, owner):
    """Non-admin actor with a limited permission set. Used to prove the permission matrix."""
    from apps.sales.access.actor import SalesActor
    from apps.tenants.models import TenantMembership

    membership = TenantMembership.objects.resolve_for(owner, tenant)
    limited = frozenset({
        "sales.order.view",
        "sales.customer.view",
        "sales.reservation.view",
        "sales.fulfilment.view",
        "sales.dispatch.view",
        "sales.return.view",
        "sales.policy.view",
        "sales.note.view",
        "sales.report.view",
    })
    return SalesActor(
        user_id=str(owner.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk) if membership else "",
        email=owner.email,
        user_type=owner.user_type,
        role_codes=frozenset(["sales_viewer"]) if membership else frozenset(),
        permission_codes=limited,
        is_tenant_owner=False,
        is_tenant_admin=False,
        warehouse_ids=frozenset(),
        sales_policy_snapshot={},
    )


@pytest.fixture
def scoped_client(scoped_actor, tenant, owner):
    """HTTP client where the request will resolve to a limited actor via header override.

    Instead of a fake JWT path, we rely on the same user (owner) but the actor's
    permissions will be monkeypatched on request by a context manager fixture.
    """
    from apps.accounts.constants import UserStatus
    from apps.accounts.services.auth.jwt import JWTService
    from apps.accounts.services.auth.session import SessionService
    owner.status = UserStatus.ACTIVE
    owner.is_active = True
    owner.is_email_verified = True
    owner.save(update_fields=["status", "is_active", "is_email_verified"])
    session = SessionService.create_session(user=owner, tenant=tenant)
    tokens = JWTService.issue_tokens(user=owner, tenant=tenant, session=session)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


@pytest.fixture
def patch_sales_actor(monkeypatch):
    """Force resolve_sales_actor to return a specific actor."""
    def _apply(actor):
        def _resolve(request):
            request.sales_actor = actor
            return actor

        import apps.sales.access.actor as actor_mod
        monkeypatch.setattr(actor_mod, "resolve_sales_actor", _resolve)
        import apps.sales.api.permissions.base as perm_base
        monkeypatch.setattr(perm_base, "resolve_sales_actor", _resolve)
    return _apply


@pytest.fixture
def customer(tenant):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=tenant)


@pytest.fixture
def order(tenant, owner, warehouse, customer):
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    return SalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer, created_by=owner, updated_by=owner)


@pytest.fixture
def order_with_lines(order):
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory
    SalesOrderLineFactory(order=order, sku="API-SKU-1", quantity_ordered=3, unit_price=15)
    SalesOrderLineFactory(order=order, sku="API-SKU-2", quantity_ordered=2, unit_price=20)
    return order


@pytest.fixture
def reservation(order_with_lines):
    from apps.sales.tests.factories.reservation import ReservationFactory
    return ReservationFactory(order=order_with_lines)


@pytest.fixture
def fulfilment(order_with_lines):
    from apps.sales.tests.factories.fulfilment import FulfilmentFactory
    return FulfilmentFactory(order=order_with_lines)


@pytest.fixture
def dispatch(order_with_lines):
    from apps.sales.tests.factories.dispatch import DispatchFactory
    return DispatchFactory(order=order_with_lines)


@pytest.fixture
def return_order(order_with_lines):
    from apps.sales.constants import ReturnDisposition, ReturnReason
    from apps.sales.models import ReturnOrderLine
    from apps.sales.tests.factories.return_order import ReturnOrderFactory
    return_order = ReturnOrderFactory(order=order_with_lines, reason=ReturnReason.DAMAGED)
    order_line = order_with_lines.lines.active().first()
    ReturnOrderLine.objects.create(
        tenant=return_order.tenant,
        return_order=return_order,
        order_line=order_line,
        sku=order_line.sku,
        product=order_line.product,
        product_name=order_line.product_name,
        warehouse=order_line.warehouse,
        disposition=ReturnDisposition.PENDING_INSPECTION,
        quantity_returned=1,
        unit_price=order_line.unit_price,
    )
    return return_order


@pytest.fixture
def sales_policy(tenant):
    from apps.sales.tests.factories.sales_policy import SalesPolicyFactory
    return SalesPolicyFactory(tenant=tenant)