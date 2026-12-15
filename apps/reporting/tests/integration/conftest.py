# apps/reporting/tests/integration/conftest.py
import pytest

__all__ = []


@pytest.fixture
def e2e_tenant(db):
    """Full-stack tenant: active, settings row, one of each source-app entity."""
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="e2e-owner@test.local", username="e2e_owner", password="pw-123")
    tenant = create_tenant(actor=owner, slug="e2e-tenant", name="E2E Tenant")
    tenant.timezone = "UTC"
    tenant.currency = "USD"
    tenant.save(update_fields=["timezone", "currency"])
    return tenant


@pytest.fixture
def e2e_owner(e2e_tenant):
    return e2e_tenant.owner


@pytest.fixture
def e2e_membership(e2e_tenant, e2e_owner):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.resolve_for(e2e_owner, e2e_tenant)


@pytest.fixture
def e2e_actor(e2e_tenant, e2e_owner, e2e_membership):
    from apps.accounts.access.actor import Actor
    from apps.reporting.access.policies import REPORTING_POLICIES
    permission_codes = frozenset(perm for policy in REPORTING_POLICIES for perm in policy.required_permissions)
    permission_codes |= frozenset({"account.view", "account.mfa.view", "catalog.product.view"})
    return Actor(
        user_id=str(e2e_owner.pk),
        tenant_id=str(e2e_tenant.pk),
        membership_id=str(e2e_membership.pk) if e2e_membership else "",
        email=e2e_owner.email,
        user_type=e2e_owner.user_type,
        role_codes=frozenset([e2e_membership.role]) if e2e_membership else frozenset(),
        permission_codes=permission_codes,
        is_tenant_owner=True,
        is_tenant_admin=True,
    )


@pytest.fixture
def e2e_scope(e2e_tenant, e2e_actor):
    from apps.reporting.access.report_scope import build_report_scope
    return build_report_scope(tenant=e2e_tenant, actor=e2e_actor, timezone_name="UTC")


@pytest.fixture(autouse=True)
def bind_e2e_actor(request):
    if "e2e_scope" not in request.fixturenames:
        yield
        return

    from apps.common.services.context import request_context

    scope = request.getfixturevalue("e2e_scope")
    with request_context(actor=scope.actor, tenant=scope.tenant):
        yield


@pytest.fixture
def e2e_warehouse(e2e_tenant, e2e_owner):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=e2e_tenant, code="E2E-WH-1", slug="e2e-wh-1", name="E2E WH",
        status=WarehouseStatus.ACTIVE, created_by=e2e_owner, updated_by=e2e_owner,
    )
    WarehouseSettings.objects.create(tenant=e2e_tenant, warehouse=w, created_by=e2e_owner, updated_by=e2e_owner)
    return w


@pytest.fixture
def e2e_category(e2e_tenant, e2e_owner):
    from apps.catalog.models import Category
    return Category.objects.create(
        tenant=e2e_tenant, name="E2E Tools", slug="e2e-tools",
        status="active", created_by=e2e_owner, updated_by=e2e_owner,
    )


@pytest.fixture
def e2e_product(e2e_tenant, e2e_owner, e2e_category):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=e2e_tenant, name="E2E Widget", sku="E2E-W-001",
        category=e2e_category, status="active",
        is_stock_tracked=True, is_purchasable=True, is_sellable=True,
        created_by=e2e_owner, updated_by=e2e_owner,
    )


@pytest.fixture
def e2e_stock_balance(e2e_tenant, e2e_warehouse, e2e_product, e2e_owner):
    from apps.inventory.models import StockBalance
    return StockBalance.objects.create(
        tenant=e2e_tenant, warehouse=e2e_warehouse, product=e2e_product,
        quantity_on_hand=100, quantity_reserved=10,
        created_by=e2e_owner, updated_by=e2e_owner,
    )


@pytest.fixture
def e2e_supplier(e2e_tenant, e2e_owner):
    from apps.suppliers.models import Supplier
    return Supplier.objects.create(
        tenant=e2e_tenant, name="E2E Supplier", code="E2E-SUP-001",
        status="active", created_by=e2e_owner, updated_by=e2e_owner,
    )


@pytest.fixture
def e2e_customer(e2e_tenant, e2e_owner):
    from apps.sales.models import Customer
    return Customer.objects.create(
        tenant=e2e_tenant, name="E2E Customer", status="active",
        created_by=e2e_owner, updated_by=e2e_owner,
    )


@pytest.fixture
def e2e_mfa_device(e2e_tenant, e2e_owner):
    from apps.accounts.models import MFADevice
    return MFADevice.objects.create(
        tenant=e2e_tenant, user=e2e_owner, mfa_type="totp", is_active=True,
    )


@pytest.fixture
def e2e_tenant_with_mfa(e2e_tenant, e2e_owner):
    """Set the owner user to active + mfa-enabled so mfa adoption rate is non-zero."""
    from apps.accounts.constants import UserStatus
    e2e_owner.status = UserStatus.ACTIVE
    e2e_owner.is_active = True
    e2e_owner.is_mfa_enabled = True
    e2e_owner.is_email_verified = True
    e2e_owner.save(update_fields=["status", "is_active", "is_mfa_enabled", "is_email_verified"])
    return e2e_owner