# apps/sales/tests/integration/conftest.py

import pytest
from decimal import Decimal
from django.utils import timezone


@pytest.fixture
def tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="int-owner@test.local", username="int_owner", password="pw-123")
    return create_tenant(actor=owner, slug="int-tenant", name="Integration Tenant")


@pytest.fixture
def owner(tenant):
    return tenant.owner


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
def warehouse(tenant, owner):
    from apps.warehouse.constants import WarehouseStatus
    from apps.warehouse.models import Warehouse, WarehouseSettings
    w = Warehouse.objects.create(
        tenant=tenant, code="WH-INT-0001", slug="int-warehouse",
        name="Integration Warehouse", status=WarehouseStatus.ACTIVE,
        created_by=owner, updated_by=owner,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner, updated_by=owner)
    return w


@pytest.fixture
def unit_of_measure(tenant, owner):
    from apps.catalog.constants import CatalogStatus, UnitOfMeasureType
    from apps.catalog.models import UnitOfMeasure
    return UnitOfMeasure.objects.create(
        tenant=tenant,
        code="UOM-INT-UNIT",
        name="Unit",
        uom_type=UnitOfMeasureType.COUNT,
        status=CatalogStatus.ACTIVE,
        created_by=owner,
        updated_by=owner,
    )


@pytest.fixture
def category(tenant, owner):
    from apps.catalog.constants import CatalogStatus
    from apps.catalog.models import Category
    return Category.objects.create(
        tenant=tenant,
        name="Integration Category",
        slug="int-category",
        status=CatalogStatus.ACTIVE,
        created_by=owner,
        updated_by=owner,
    )


@pytest.fixture
def product(tenant, owner, category, unit_of_measure):
    from apps.catalog.constants import CatalogStatus, ProductLifecycleStage
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=tenant,
        category=category,
        unit_of_measure=unit_of_measure,
        sku="INT-SKU-0001",
        name="Integration Product",
        status=CatalogStatus.ACTIVE,
        lifecycle_stage=ProductLifecycleStage.ACTIVE,
        is_stock_tracked=True,
        is_sellable=True,
        is_purchasable=True,
        created_by=owner,
        updated_by=owner,
    )


@pytest.fixture
def stock_balance(tenant, product, warehouse, owner):
    from apps.inventory.models import StockBalance
    return StockBalance.objects.create(
        tenant=tenant,
        product=product,
        warehouse=warehouse,
        quantity_on_hand=Decimal("100"),
        quantity_reserved=Decimal("0"),
        created_by=owner,
        updated_by=owner,
    )


@pytest.fixture
def customer(tenant):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=tenant)


def _stock(tenant, product, warehouse):
    from apps.inventory.models import StockBalance
    return StockBalance.objects.for_tenant(tenant).filter(product=product, warehouse=warehouse).first()


def _assert_stock(tenant, product, warehouse, *, on_hand=None, reserved=None):
    balance = _stock(tenant, product, warehouse)
    if on_hand is not None:
        assert balance.quantity_on_hand == Decimal(str(on_hand)), f"expected on_hand={on_hand}, got {balance.quantity_on_hand}"
    if reserved is not None:
        assert balance.quantity_reserved == Decimal(str(reserved)), f"expected reserved={reserved}, got {balance.quantity_reserved}"
    return balance


@pytest.fixture
def stock_assert(tenant):
    return lambda product, warehouse, **kwargs: _assert_stock(tenant, product, warehouse, **kwargs)