# apps/reporting/tests/data/conftest.py
import pytest

__all__ = []


@pytest.fixture
def data_tenant(db):
    """A tenant with a real settings row for timezone/currency reads."""
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="data-owner@test.local", username="data_owner", password="test-pass-123")
    tenant = create_tenant(actor=owner, slug="data-tenant", name="Data Tenant")
    return tenant


@pytest.fixture
def data_other_tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="data-other@test.local", username="data_other", password="test-pass-123")
    return create_tenant(actor=owner, slug="data-other-tenant", name="Data Other Tenant")


@pytest.fixture
def data_user(data_tenant):
    from apps.accounts.constants import UserStatus
    from apps.accounts.models import User
    user = User.objects.create_user(email="data-user@test.local", username="data_user", password="test-pass-123")
    user.status = UserStatus.ACTIVE
    user.save(update_fields=["status", "updated_at"])
    return user


@pytest.fixture
def data_other_user(data_other_tenant):
    from apps.accounts.models import User
    return User.objects.create_user(email="data-other-user@test.local", username="data_other_user", password="test-pass-123")


@pytest.fixture
def data_membership(data_tenant, data_user):
    from apps.tenants.models import TenantMembership
    return TenantMembership.objects.create(tenant=data_tenant, user=data_user, role="tenant_admin", status="active", is_active=True)


@pytest.fixture
def data_actor(data_tenant, data_user, data_membership):
    from apps.accounts.access.actor import Actor
    return Actor(
        user_id=str(data_user.pk),
        tenant_id=str(data_tenant.pk),
        membership_id=str(data_membership.pk),
        email=data_user.email,
        user_type=getattr(data_user, "user_type", "tenant"),
        is_tenant_owner=True,
        is_tenant_admin=True,
    )


@pytest.fixture
def data_scope(data_tenant, data_actor):
    from apps.reporting.access.report_scope import build_report_scope
    return build_report_scope(tenant=data_tenant, actor=data_actor, timezone_name="UTC")


@pytest.fixture
def data_other_scope(data_other_tenant, data_other_user):
    from apps.reporting.access.report_scope import build_report_scope
    return build_report_scope(tenant=data_other_tenant, timezone_name="UTC")


@pytest.fixture
def data_warehouse(data_tenant, data_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=data_tenant, code="DATA-WH-1", slug="data-wh-1", name="Data WH 1",
        status=WarehouseStatus.ACTIVE, created_by=data_user, updated_by=data_user,
    )
    WarehouseSettings.objects.create(tenant=data_tenant, warehouse=w, created_by=data_user, updated_by=data_user)
    return w


@pytest.fixture
def data_second_warehouse(data_tenant, data_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=data_tenant, code="DATA-WH-2", slug="data-wh-2", name="Data WH 2",
        status=WarehouseStatus.ACTIVE, created_by=data_user, updated_by=data_user,
    )
    WarehouseSettings.objects.create(tenant=data_tenant, warehouse=w, created_by=data_user, updated_by=data_user)
    return w


@pytest.fixture
def data_other_warehouse(data_other_tenant, data_other_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus
    w = Warehouse.objects.create(
        tenant=data_other_tenant, code="DATA-OWH-1", slug="data-owh-1", name="Data Other WH",
        status=WarehouseStatus.ACTIVE, created_by=data_other_user, updated_by=data_other_user,
    )
    WarehouseSettings.objects.create(tenant=data_other_tenant, warehouse=w, created_by=data_other_user, updated_by=data_other_user)
    return w


@pytest.fixture
def data_category(data_tenant, data_user):
    from apps.catalog.models import Category
    return Category.objects.create(
        tenant=data_tenant, name="Data Tools", slug="data-tools",
        status="active", created_by=data_user, updated_by=data_user,
    )


@pytest.fixture
def data_product(data_tenant, data_user, data_category):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=data_tenant, name="Data Widget", sku="DATA-W-001",
        category=data_category, status="active", is_stock_tracked=True,
        is_purchasable=True, is_sellable=True,
        created_by=data_user, updated_by=data_user,
    )


@pytest.fixture
def data_second_product(data_tenant, data_user, data_category):
    from apps.catalog.models import Product
    return Product.objects.create(
        tenant=data_tenant, name="Data Gadget", sku="DATA-G-002",
        category=data_category, status="active", is_stock_tracked=True,
        created_by=data_user, updated_by=data_user,
    )


@pytest.fixture
def data_other_product(data_other_tenant, data_other_user):
    from apps.catalog.models import Category, Product
    cat = Category.objects.create(
        tenant=data_other_tenant, name="Other Cat", slug="other-cat",
        status="active", created_by=data_other_user, updated_by=data_other_user,
    )
    return Product.objects.create(
        tenant=data_other_tenant, name="Other Product", sku="OTHER-P-001",
        category=cat, status="active", is_stock_tracked=True,
        created_by=data_other_user, updated_by=data_other_user,
    )


@pytest.fixture
def data_stock_balance(data_tenant, data_warehouse, data_product):
    from apps.inventory.models import StockBalance
    return StockBalance.objects.create(
        tenant=data_tenant, warehouse=data_warehouse, product=data_product,
        quantity_on_hand=100, quantity_reserved=10,
    )


@pytest.fixture
def data_other_stock_balance(data_other_tenant, data_other_warehouse, data_other_product):
    from apps.inventory.models import StockBalance
    return StockBalance.objects.create(
        tenant=data_other_tenant, warehouse=data_other_warehouse, product=data_other_product,
        quantity_on_hand=500, quantity_reserved=0,
    )


@pytest.fixture
def data_supplier(data_tenant, data_user):
    from apps.suppliers.models import Supplier
    return Supplier.objects.create(
        tenant=data_tenant, name="Data Supplier", code="DATA-SUP-1",
        status="active", created_by=data_user, updated_by=data_user,
    )


@pytest.fixture
def data_other_supplier(data_other_tenant, data_other_user):
    from apps.suppliers.models import Supplier
    return Supplier.objects.create(
        tenant=data_other_tenant, name="Other Supplier", code="OTHER-SUP-1",
        status="active", created_by=data_other_user, updated_by=data_other_user,
    )


@pytest.fixture
def data_sales_customer(data_tenant, data_user):
    from apps.sales.models import Customer
    return Customer.objects.create(
        tenant=data_tenant, name="Data Customer",
        status="active", created_by=data_user, updated_by=data_user,
    )


@pytest.fixture
def data_mfa_device(data_tenant, data_user):
    from django.utils import timezone
    from apps.accounts.models import MFADevice
    data_user.is_mfa_enabled = True
    data_user.save(update_fields=["is_mfa_enabled", "updated_at"])
    return MFADevice.objects.create(
        tenant=data_tenant, user=data_user, mfa_type="totp",
        is_active=True, is_primary=True, confirmed_at=timezone.now(),
    )


@pytest.fixture
def provider_records(
    data_tenant,
    data_user,
    data_warehouse,
    data_second_warehouse,
    data_category,
    data_product,
    data_supplier,
    data_sales_customer,
    data_mfa_device,
):
    """Create one representative record for each provider model family."""
    from django.utils import timezone

    from apps.accounts.tests.factories import (
        APIKeyFactory,
        EmailVerificationFactory,
        PasswordResetFactory,
        PermissionFactory,
        RoleFactory,
        SessionFactory,
    )
    from apps.accounts.constants import LoginAttemptResult
    from apps.accounts.models import LoginAttempt
    from apps.catalog.tests.factories import (
        ProductAttributeFactory,
        ProductAttributeValueFactory,
        ProductImageFactory,
        ProductVariantFactory,
        UnitOfMeasureFactory,
    )
    from apps.inventory.tests.factories import (
        MovementReferenceFactory,
        StockAdjustmentFactory,
        StockAdjustmentLineFactory,
        StockCountFactory,
        StockCountLineFactory,
        StockMovementFactory,
        StockMovementReasonFactory,
        StockReservationFactory,
        StockTransferFactory,
        StockTransferLineFactory,
    )
    from apps.procurement.tests.factories import (
        GoodsReceiptFactory,
        GoodsReceiptLineFactory,
        PurchaseOrderFactory,
        PurchaseOrderLineFactory,
        PurchaseRequestFactory,
        PurchaseRequestLineFactory,
        SequenceFactory,
        SupplierOrderReferenceFactory,
    )
    from apps.procurement.constants import ApprovalTargetType
    from apps.procurement.models import Approval
    from apps.reporting.tests.factories import (
        ActivityFeedEntryFactory,
        AuditActivityEntryFactory,
        DailyMovementAggregateFactory,
        DailyProcurementAggregateFactory,
        DailySalesAggregateFactory,
        DailyStockSnapshotFactory,
        DailySupplierAggregateFactory,
        DailyWarehouseAggregateFactory,
        MovementAggregateFactory,
        ProcurementAggregateFactory,
        ReportExportJobFactory,
        ReportRunFactory,
        SalesAggregateFactory,
        SavedReportDefinitionFactory,
        StockAggregateFactory,
        SupplierAggregateFactory,
        WarehouseAggregateFactory,
    )
    from apps.sales.tests.factories import (
        DispatchedSalesOrderFactory,
        DispatchFactory,
        FulfilmentFactory,
        ReservationFactory,
        ReturnOrderFactory,
        SalesOrderFactory,
        SalesOrderLineFactory,
        SalesPolicyFactory,
    )
    from apps.suppliers.tests.factories import (
        SupplierAddressFactory,
        SupplierBankAccountFactory,
        SupplierCategoryFactory,
        SupplierContactFactory,
        SupplierDocumentFactory,
        SupplierNoteFactory,
        SupplierQuotaFactory,
        SupplierSettingFactory,
    )
    from apps.tenants.tests.factories import (
        TenantDomainFactory,
        TenantInvitationFactory,
        TenantQuotaFactory,
    )
    from apps.warehouse.tests.factories import AssignmentFactory, CapacityFactory, LocationFactory

    account_records = {
        "session": SessionFactory(tenant=data_tenant, user=data_user),
        "api_key": APIKeyFactory(tenant=data_tenant, user=data_user),
        "role": RoleFactory(tenant=data_tenant),
        "permission": PermissionFactory(tenant=data_tenant),
        "password_reset": PasswordResetFactory(user=data_user),
        "email_verification": EmailVerificationFactory(user=data_user),
        "login_attempt": LoginAttempt.objects.create(
            user=data_user,
            email=data_user.email,
            result=LoginAttemptResult.INVALID_CREDENTIALS,
            ip_address="192.0.2.10",
            failure_reason="invalid_credentials",
        ),
        "mfa_device": data_mfa_device,
    }

    uom = UnitOfMeasureFactory(tenant=data_tenant)
    attribute = ProductAttributeFactory(tenant=data_tenant)
    catalog_records = {
        "uom": uom,
        "attribute": attribute,
        "attribute_value": ProductAttributeValueFactory(
            tenant=data_tenant, attribute=attribute, product=data_product
        ),
        "variant": ProductVariantFactory(tenant=data_tenant, product=data_product),
        "image": ProductImageFactory(
            tenant=data_tenant, product=data_product, is_primary=True
        ),
    }

    reason = StockMovementReasonFactory(tenant=data_tenant)
    transfer = StockTransferFactory(
        tenant=data_tenant,
        source_warehouse=data_warehouse,
        destination_warehouse=data_second_warehouse,
    )
    adjustment = StockAdjustmentFactory(
        tenant=data_tenant, warehouse=data_warehouse, reason=reason
    )
    count = StockCountFactory(tenant=data_tenant, warehouse=data_warehouse)
    inventory_records = {
        "reason": reason,
        "movement": StockMovementFactory(
            tenant=data_tenant, product=data_product, warehouse=data_warehouse
        ),
        "reservation": StockReservationFactory(
            tenant=data_tenant, product=data_product, warehouse=data_warehouse
        ),
        "transfer": transfer,
        "transfer_line": StockTransferLineFactory(
            transfer=transfer, product=data_product
        ),
        "adjustment": adjustment,
        "adjustment_line": StockAdjustmentLineFactory(
            adjustment=adjustment, product=data_product
        ),
        "count": count,
        "count_line": StockCountLineFactory(count=count, product=data_product),
        "reference": MovementReferenceFactory(tenant=data_tenant),
    }

    request = PurchaseRequestFactory(tenant=data_tenant)
    order = PurchaseOrderFactory(
        supplier=data_supplier, destination_warehouse=data_warehouse
    )
    order_line = PurchaseOrderLineFactory(
        purchase_order=order, product=data_product
    )
    receipt = GoodsReceiptFactory(
        purchase_order=order, status="posted", posted_at=timezone.now()
    )
    procurement_records = {
        "request": request,
        "request_line": PurchaseRequestLineFactory(
            purchase_request=request, product=data_product
        ),
        "order": order,
        "order_line": order_line,
        "receipt": receipt,
        "receipt_line": GoodsReceiptLineFactory(
            goods_receipt=receipt, purchase_order_line=order_line, status="posted"
        ),
        "approval": Approval.objects.create(
            tenant=data_tenant,
            target_type=ApprovalTargetType.PURCHASE_ORDER,
            target_id=str(order.pk),
        ),
        "sequence": SequenceFactory(tenant=data_tenant),
        "supplier_reference": SupplierOrderReferenceFactory(
            purchase_order=order
        ),
    }

    sales_order = SalesOrderFactory(
        tenant=data_tenant, customer=data_sales_customer, warehouse=data_warehouse
    )
    sales_line = SalesOrderLineFactory(
        order=sales_order, product=data_product
    )
    dispatched_order = DispatchedSalesOrderFactory(
        tenant=data_tenant, customer=data_sales_customer, warehouse=data_warehouse
    )
    sales_records = {
        "order": sales_order,
        "line": sales_line,
        "reservation": ReservationFactory(
            order=sales_order, line=sales_line, product_id=data_product.pk
        ),
        "fulfilment": FulfilmentFactory(order=sales_order),
        "dispatch": DispatchFactory(order=sales_order),
        "return": ReturnOrderFactory(order=dispatched_order),
        "customer": data_sales_customer,
        "policy": SalesPolicyFactory(tenant=data_tenant),
    }

    supplier_records = {
        "contact": SupplierContactFactory(
            supplier=data_supplier, created_by=data_user, updated_by=data_user
        ),
        "address": SupplierAddressFactory(
            supplier=data_supplier, created_by=data_user, updated_by=data_user
        ),
        "document": SupplierDocumentFactory(
            supplier=data_supplier, created_by=data_user, updated_by=data_user
        ),
        "category": SupplierCategoryFactory(
            tenant=data_tenant, created_by=data_user, updated_by=data_user
        ),
        "bank_account": SupplierBankAccountFactory(
            supplier=data_supplier, created_by=data_user, updated_by=data_user
        ),
        "note": SupplierNoteFactory(
            supplier=data_supplier, created_by=data_user, updated_by=data_user
        ),
        "setting": SupplierSettingFactory(
            tenant=data_tenant, created_by=data_user, updated_by=data_user
        ),
        "quota": SupplierQuotaFactory(
            tenant=data_tenant, created_by=data_user, updated_by=data_user
        ),
    }

    tenant_records = {
        "invitation": TenantInvitationFactory(
            tenant=data_tenant,
            token_hash="provider-test-invitation",
            expires_at=timezone.now() + timezone.timedelta(days=30),
        ),
        "domain": TenantDomainFactory(tenant=data_tenant),
        "quota": TenantQuotaFactory(tenant=data_tenant, key="provider_test_quota"),
    }

    location = LocationFactory(warehouse=data_warehouse)
    warehouse_records = {
        "location": location,
        "assignment": AssignmentFactory(warehouse=data_warehouse, user=data_user),
        "warehouse_capacity": CapacityFactory(warehouse=data_warehouse),
        "location_capacity": CapacityFactory(
            warehouse=data_warehouse, location=location
        ),
    }

    reporting_records = {
        "daily_stock": DailyStockSnapshotFactory(
            tenant=data_tenant, warehouse=data_warehouse, product=data_product
        ),
        "daily_movement": DailyMovementAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse, product=data_product
        ),
        "daily_sales": DailySalesAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse, customer=data_sales_customer
        ),
        "daily_procurement": DailyProcurementAggregateFactory(
            tenant=data_tenant,
            warehouse=data_warehouse,
            supplier=data_supplier,
            product=data_product,
        ),
        "daily_supplier": DailySupplierAggregateFactory(
            tenant=data_tenant, supplier=data_supplier
        ),
        "daily_warehouse": DailyWarehouseAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse
        ),
        "stock": StockAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse, product=data_product
        ),
        "movement": MovementAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse, product=data_product
        ),
        "sales": SalesAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse, customer=data_sales_customer
        ),
        "procurement": ProcurementAggregateFactory(
            tenant=data_tenant,
            warehouse=data_warehouse,
            supplier=data_supplier,
            product=data_product,
        ),
        "supplier": SupplierAggregateFactory(
            tenant=data_tenant, supplier=data_supplier
        ),
        "warehouse": WarehouseAggregateFactory(
            tenant=data_tenant, warehouse=data_warehouse
        ),
        "activity": ActivityFeedEntryFactory(
            tenant=data_tenant, actor=data_user, warehouse=data_warehouse
        ),
        "audit_activity": AuditActivityEntryFactory(
            tenant=data_tenant, actor=data_user
        ),
        "export_job": ReportExportJobFactory(
            tenant=data_tenant, requested_by=data_user, warehouse=data_warehouse
        ),
        "saved_report": SavedReportDefinitionFactory(
            tenant=data_tenant, owner=data_user
        ),
        "report_run": ReportRunFactory(
            tenant=data_tenant, actor=data_user, warehouse=data_warehouse
        ),
    }

    return {
        "accounts": account_records,
        "catalog": catalog_records,
        "inventory": inventory_records,
        "procurement": procurement_records,
        "sales": sales_records,
        "suppliers": supplier_records,
        "tenants": tenant_records,
        "warehouse": warehouse_records,
        "reporting": reporting_records,
        "purchase_request": request,
        "purchase_order": order,
        "sales_order": sales_order,
    }