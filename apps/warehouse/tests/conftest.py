import pytest


@pytest.fixture
def owner_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="warehouse-owner@test.local", username="warehouse_owner", password="test-pass-123")


@pytest.fixture
def other_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="warehouse-other@test.local", username="warehouse_other", password="test-pass-123")


@pytest.fixture
def third_user(db):
    from apps.accounts.models import User
    return User.objects.create_user(email="warehouse-third@test.local", username="warehouse_third", password="test-pass-123")


@pytest.fixture
def tenant(owner_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=owner_user, slug="warehouse-test", name="Warehouse Test Tenant")


@pytest.fixture
def other_tenant(other_user):
    from apps.tenants.services import create_tenant
    return create_tenant(actor=other_user, slug="warehouse-other", name="Warehouse Other Tenant")


@pytest.fixture
def two_tenants(tenant, other_tenant):
    return tenant, other_tenant


@pytest.fixture
def actor(tenant, owner_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.warehouse.access.policies import WAREHOUSE_POLICIES

    membership = TenantMembership.objects.resolve_for(owner_user, tenant)
    permission_codes = frozenset(
        perm for policy in WAREHOUSE_POLICIES for perm in policy.required_permissions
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
def other_actor(other_tenant, other_user):
    from apps.accounts.access.actor import Actor
    from apps.tenants.models import TenantMembership
    from apps.warehouse.access.policies import WAREHOUSE_POLICIES

    membership = TenantMembership.objects.resolve_for(other_user, other_tenant)
    permission_codes = frozenset(
        perm for policy in WAREHOUSE_POLICIES for perm in policy.required_permissions
    )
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
        code="WH-0001",
        slug="main-warehouse",
        name="Main Warehouse",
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
        code="WH-0002",
        slug="other-warehouse",
        name="Other Warehouse",
        status=WarehouseStatus.ACTIVE,
        created_by=other_user,
        updated_by=other_user,
    )
    WarehouseSettings.objects.create(tenant=other_tenant, warehouse=w, created_by=other_user, updated_by=other_user)
    return w


@pytest.fixture
def location(warehouse, owner_user):
    from apps.warehouse.models import Location
    from apps.warehouse.constants import LocationStatus, LocationType
    return Location.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        code="LOC-0001",
        slug="location-1",
        name="Location 1",
        location_type=LocationType.BIN,
        status=LocationStatus.ACTIVE,
        path="LOC-0001",
        depth=0,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def child_location(warehouse, location, owner_user):
    from apps.warehouse.models import Location
    from apps.warehouse.constants import LocationStatus, LocationType
    return Location.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        parent=location,
        code="LOC-0002",
        slug="location-2",
        name="Location 2",
        location_type=LocationType.BIN,
        status=LocationStatus.ACTIVE,
        path="LOC-0001/LOC-0002",
        depth=1,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def assignment(warehouse, owner_user):
    from apps.warehouse.models import UserWarehouseAssignment
    from apps.warehouse.constants import AssignmentRole, AssignmentStatus
    return UserWarehouseAssignment.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        user=owner_user,
        role=AssignmentRole.MANAGER,
        status=AssignmentStatus.ACTIVE,
        is_primary=True,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def capacity(warehouse, owner_user):
    from apps.warehouse.models import WarehouseCapacity
    from apps.warehouse.constants import CapacityUnit
    return WarehouseCapacity.objects.create(
        tenant=warehouse.tenant,
        warehouse=warehouse,
        unit=CapacityUnit.UNIT,
        capacity=1000,
        used=0,
        is_enabled=True,
        created_by=owner_user,
        updated_by=owner_user,
    )


@pytest.fixture
def settings_obj(warehouse):
    from apps.warehouse.models import WarehouseSettings
    return WarehouseSettings.objects.for_warehouse(warehouse).first()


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