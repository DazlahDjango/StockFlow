import pytest


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="procurement-owner@test.local", username="procurement_owner", password="test-pass-123")


@pytest.fixture
def other_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="procurement-other@test.local", username="procurement_other", password="test-pass-123")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="procurement-test", name="Procurement Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="procurement-other", name="Procurement Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.procurement.access.policies import PROCUREMENT_POLICIES

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(perm for policy in PROCUREMENT_POLICIES for perm in policy.required_permissions)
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
    from apps.procurement.access.policies import PROCUREMENT_POLICIES

    membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    permission_codes = frozenset(perm for policy in PROCUREMENT_POLICIES for perm in policy.required_permissions)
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
def warehouse(tenant, owner_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=tenant,
        code="WH-PRO-0001",
        slug="procurement-main-warehouse",
        name="Procurement Main Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=owner_user,
        updated_by=owner_user,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner_user, updated_by=owner_user)
    return w


@pytest.fixture
def other_warehouse(other_tenant, other_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=other_tenant,
        code="WH-PRO-0002",
        slug="procurement-other-warehouse",
        name="Procurement Other Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=other_user,
        updated_by=other_user,
    )
    WarehouseSettings.objects.create(tenant=other_tenant, warehouse=w, created_by=other_user, updated_by=other_user)
    return w


@pytest.fixture
def supplier(tenant, owner_user):
    from apps.suppliers.models import Supplier
    return Supplier.objects.create(
        tenant=tenant,
        name="Acme Supplies",
        slug="acme-supplies",
        status="active",
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def other_supplier(other_tenant, other_user):
    from apps.suppliers.models import Supplier
    return Supplier.objects.create(
        tenant=other_tenant,
        name="Other Supplies",
        slug="other-supplies",
        status="active",
        created_by=other_user,
        updated_by=other_user,
    )


@pytest.fixture
def product(tenant, owner_user):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=tenant,
        sku="SKU-PRO-0001",
        slug="sku-pro-0001",
        name="Procurement Test Product",
        is_purchasable=True,
        is_stock_tracked=True,
        status="active",
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def other_product(other_tenant, other_user):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=other_tenant,
        sku="SKU-PRO-0002",
        slug="sku-pro-0002",
        name="Other Tenant Product",
        is_purchasable=True,
        is_stock_tracked=True,
        status="active",
        created_by=other_user,
        updated_by=other_user,
    )


@pytest.fixture
def purchase_request(tenant, owner_user, warehouse, supplier, product):
    from decimal import Decimal
    from apps.procurement.models import PurchaseRequest, PurchaseRequestLine
    from apps.procurement.constants import PurchaseRequestStatus
    pr = PurchaseRequest.objects.create(
        tenant=tenant,
        reference="PR-TEST-0001",
        title="Test Purchase Request",
        status=PurchaseRequestStatus.DRAFT,
        requested_by=owner_user,
        warehouse=warehouse,
        preferred_supplier=supplier,
        currency="KES",
        created_by=owner_user,
        updated_by=owner_user,
    )
    PurchaseRequestLine.objects.create(
        tenant=tenant,
        purchase_request=pr,
        product=product,
        product_sku=product.sku,
        product_name=product.name,
        unit_of_measure="PCS",
        quantity=Decimal("10.0000"),
        estimated_unit_price=Decimal("100.0000"),
        line_total=Decimal("1000.0000"),
        position=1,
        created_by=owner_user,
        updated_by=owner_user,
    )
    return pr


@pytest.fixture
def purchase_order(tenant, owner_user, warehouse, supplier, product):
    from decimal import Decimal
    from apps.procurement.models import PurchaseOrder, PurchaseOrderLine
    from apps.procurement.constants import PurchaseOrderPriority, PurchaseOrderStatus
    po = PurchaseOrder.objects.create(
        tenant=tenant,
        reference="PO-TEST-0001",
        status=PurchaseOrderStatus.DRAFT,
        priority=PurchaseOrderPriority.NORMAL,
        supplier=supplier,
        destination_warehouse=warehouse,
        requested_by=owner_user,
        currency="KES",
        created_by=owner_user,
        updated_by=owner_user,
    )
    PurchaseOrderLine.objects.create(
        tenant=tenant,
        purchase_order=po,
        product=product,
        product_sku=product.sku,
        product_name=product.name,
        unit_of_measure="PCS",
        quantity=Decimal("10.0000"),
        received_quantity=Decimal("0.0000"),
        unit_price=Decimal("100.0000"),
        discount_percent=Decimal("0.00"),
        tax_percent=Decimal("0.00"),
        line_total=Decimal("1000.0000"),
        position=1,
        created_by=owner_user,
        updated_by=owner_user,
    )
    return po


@pytest.fixture
def goods_receipt(tenant, owner_user, purchase_order):
    from decimal import Decimal
    from apps.procurement.models import GoodsReceipt, GoodsReceiptLine
    from apps.procurement.constants import GoodsReceiptStatus
    order_line = purchase_order.lines.first()
    receipt = GoodsReceipt.objects.create(
        tenant=tenant,
        reference="GR-TEST-0001",
        status=GoodsReceiptStatus.DRAFT,
        purchase_order=purchase_order,
        supplier=purchase_order.supplier,
        warehouse=purchase_order.destination_warehouse,
        received_by=owner_user,
        created_by=owner_user,
        updated_by=owner_user,
    )
    GoodsReceiptLine.objects.create(
        tenant=tenant,
        goods_receipt=receipt,
        purchase_order_line=order_line,
        product=order_line.product,
        product_sku=order_line.product_sku,
        product_name=order_line.product_name,
        unit_of_measure=order_line.unit_of_measure,
        quantity=Decimal("5.0000"),
        status="draft",
        position=1,
        created_by=owner_user,
        updated_by=owner_user,
    )
    return receipt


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