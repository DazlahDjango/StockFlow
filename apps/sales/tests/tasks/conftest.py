# apps/sales/tests/tasks/conftest.py

import pytest
from django.utils import timezone


@pytest.fixture
def tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="tasks-owner@test.local", username="tasks_owner", password="pw-123")
    return create_tenant(actor=owner, slug="tasks-tenant", name="Tasks Tenant")


@pytest.fixture
def other_tenant(db):
    from apps.accounts.models import User
    from apps.tenants.services import create_tenant
    owner = User.objects.create_user(email="tasks-other@test.local", username="tasks_other", password="pw-123")
    return create_tenant(actor=owner, slug="tasks-other", name="Tasks Other")


@pytest.fixture
def owner(tenant):
    return tenant.owner


@pytest.fixture
def warehouse(tenant, owner):
    from apps.warehouse.constants import WarehouseStatus
    from apps.warehouse.models import Warehouse, WarehouseSettings
    w = Warehouse.objects.create(
        tenant=tenant, code="WH-TASK-0001", slug="tasks-warehouse",
        name="Tasks Warehouse", status=WarehouseStatus.ACTIVE,
        created_by=owner, updated_by=owner,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner, updated_by=owner)
    return w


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
def customer(tenant):
    from apps.sales.tests.factories.customer import CustomerFactory
    return CustomerFactory(tenant=tenant)


@pytest.fixture
def expired_reservation(tenant, owner, warehouse, customer):
    from apps.sales.constants import ReservationStatus
    from apps.sales.tests.factories.reservation import ReservationFactory
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = ConfirmedSalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer)
    line = SalesOrderLineFactory(order=order, warehouse=warehouse, quantity_ordered=5)
    return ReservationFactory(
        order=order,
        line=line,
        status=ReservationStatus.ACTIVE,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )


@pytest.fixture
def active_reservation(tenant, owner, warehouse, customer):
    from apps.sales.tests.factories.reservation import ReservationFactory
    from apps.sales.tests.factories.sales_order import ConfirmedSalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = ConfirmedSalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer)
    line = SalesOrderLineFactory(order=order, warehouse=warehouse, quantity_ordered=5)
    return ReservationFactory(
        order=order,
        line=line,
        expires_at=timezone.now() + timezone.timedelta(days=7),
    )


@pytest.fixture
def expired_order(tenant, owner, warehouse, customer):
    from apps.sales.constants import SalesOrderStatus
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = SalesOrderFactory(
        tenant=tenant,
        warehouse=warehouse,
        customer=customer,
        status=SalesOrderStatus.CONFIRMED,
        expires_at=timezone.now() - timezone.timedelta(hours=1),
    )
    SalesOrderLineFactory(order=order)
    return order


@pytest.fixture
def active_order(tenant, owner, warehouse, customer):
    from apps.sales.constants import SalesOrderStatus
    from apps.sales.tests.factories.sales_order import SalesOrderFactory
    from apps.sales.tests.factories.sales_order_line import SalesOrderLineFactory

    order = SalesOrderFactory(
        tenant=tenant,
        warehouse=warehouse,
        customer=customer,
        status=SalesOrderStatus.CONFIRMED,
        expires_at=timezone.now() + timezone.timedelta(days=7),
    )
    SalesOrderLineFactory(order=order)
    return order


@pytest.fixture
def stale_audit_event(tenant, owner):
    from datetime import timedelta
    from django.utils import timezone
    from apps.common.models import AuditEvent
    from apps.common.constants import AuditAction

    event = AuditEvent.objects.create(
        tenant=tenant,
        actor=owner,
        action=AuditAction.UPDATE,
        target_type="sales.sales_order",
        target_id="legacy-id",
        metadata={"note": "old"},
    )
    AuditEvent.objects.filter(pk=event.pk).update(created_at=timezone.now() - timedelta(days=400))
    event.refresh_from_db()
    return event