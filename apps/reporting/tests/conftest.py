# apps/reporting/tests/conftest.py
import pytest


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="reporting-owner@test.local", username="reporting_owner", password="test-pass-123")


@pytest.fixture
def other_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="reporting-other@test.local", username="reporting_other", password="test-pass-123")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="reporting-test", name="Reporting Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="reporting-other", name="Reporting Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.reporting.access.policies import REPORTING_POLICIES

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in REPORTING_POLICIES for perm in policy.required_permissions
    ) | {"account.view"}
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
    from apps.reporting.access.policies import REPORTING_POLICIES

    membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    permission_codes = frozenset(
        perm for policy in REPORTING_POLICIES for perm in policy.required_permissions
    ) | {"account.view"}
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
def warehouse_actor(tenant, owner_user):
    """Actor scoped to no warehouse assignment — for the 'unrestricted' path."""
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.reporting.access.policies import REPORTING_POLICIES

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in REPORTING_POLICIES for perm in policy.required_permissions
    ) | {"account.view"}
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
def scope(tenant, actor):
    from datetime import timedelta
    from django.utils import timezone
    from apps.reporting.access.report_scope import build_report_scope

    end = timezone.localdate()
    start = end - timedelta(days=29)
    return build_report_scope(
        tenant=tenant,
        actor=actor,
        membership=None,
        start_date=start,
        end_date=end,
        timezone_name=getattr(tenant, "timezone", None) or "UTC",
    )


@pytest.fixture
def other_scope(other_tenant, other_actor):
    from datetime import timedelta
    from django.utils import timezone
    from apps.reporting.access.report_scope import build_report_scope

    end = timezone.localdate()
    start = end - timedelta(days=29)
    return build_report_scope(
        tenant=other_tenant,
        actor=other_actor,
        membership=None,
        start_date=start,
        end_date=end,
        timezone_name=getattr(other_tenant, "timezone", None) or "UTC",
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

        from apps.accounts.constants import UserType
        from apps.accounts.models.permission import Permission
        from apps.accounts.models.role import Role
        from apps.reporting.access.policies import REPORTING_POLICIES
        from apps.tenants.models import TenantMembership

        membership = TenantMembership.objects.resolve_for(user, tenant)
        role = None
        if membership is not None:
            role, _ = Role.objects.get_or_create(
                tenant=tenant,
                code=membership.role,
                defaults={
                    "name": membership.role.replace("_", " ").title(),
                    "user_type": UserType.TENANT,
                },
            )
            permission_codes = {
                permission
                for policy in REPORTING_POLICIES
                for permission in policy.required_permissions
            } | {"account.view"}
            permissions = []
            for code in permission_codes:
                resource, _, action = code.rpartition(".")
                permission, _ = Permission.objects.get_or_create(
                    tenant=tenant,
                    code=code,
                    defaults={
                        "name": code,
                        "resource": resource,
                        "action": action,
                    },
                )
                permissions.append(permission)
            role.permissions.add(*permissions)

        session = SessionService.create_session(user=user, tenant=tenant)
        tokens = JWTService.issue_tokens(user=user, tenant=tenant, session=session)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        return client

    return _build


@pytest.fixture
def reporting_warehouse(tenant, owner_user):
    """One real Warehouse for warehouse-scoped tests."""
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus

    w = Warehouse.objects.create(
        tenant=tenant,
        code="RPT-WH-0001",
        slug="reporting-warehouse",
        name="Reporting Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=owner_user,
        updated_by=owner_user,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner_user, updated_by=owner_user)
    return w


@pytest.fixture
def reporting_second_warehouse(tenant, owner_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus

    w = Warehouse.objects.create(
        tenant=tenant,
        code="RPT-WH-0002",
        slug="reporting-warehouse-2",
        name="Reporting Warehouse 2",
        status=WarehouseStatus.ACTIVE,
        created_by=owner_user,
        updated_by=owner_user,
    )
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w, created_by=owner_user, updated_by=owner_user)
    return w


@pytest.fixture
def other_reporting_warehouse(other_tenant, other_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.constants import WarehouseStatus

    w = Warehouse.objects.create(
        tenant=other_tenant,
        code="RPT-WH-0003",
        slug="other-reporting-warehouse",
        name="Other Reporting Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=other_user,
        updated_by=other_user,
    )
    WarehouseSettings.objects.create(tenant=other_tenant, warehouse=w, created_by=other_user, updated_by=other_user)
    return w


@pytest.fixture
def reporting_product(tenant):
    from apps.catalog.tests.factories import ProductFactory

    return ProductFactory(tenant=tenant)


@pytest.fixture
def reporting_second_product(tenant):
    from apps.catalog.tests.factories import ProductFactory

    return ProductFactory(tenant=tenant)


@pytest.fixture
def reporting_customer(tenant):
    from apps.sales.tests.factories.customer import CustomerFactory

    return CustomerFactory(tenant=tenant)


@pytest.fixture
def reporting_second_customer(tenant):
    from apps.sales.tests.factories.customer import CustomerFactory

    return CustomerFactory(tenant=tenant)


@pytest.fixture
def reporting_supplier(tenant):
    from apps.suppliers.tests.factories import SupplierFactory

    return SupplierFactory(tenant=tenant)


@pytest.fixture
def reporting_second_supplier(tenant):
    from apps.suppliers.tests.factories import SupplierFactory

    return SupplierFactory(tenant=tenant)


@pytest.fixture
def reporting_reason(tenant):
    from apps.inventory.tests.factories import StockMovementReasonFactory

    return StockMovementReasonFactory(tenant=tenant)


@pytest.fixture
def reporting_second_reason(tenant):
    from apps.inventory.tests.factories import StockMovementReasonFactory

    return StockMovementReasonFactory(tenant=tenant)