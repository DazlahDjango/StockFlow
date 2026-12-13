from apps.accounts.access.actor import Actor
from apps.common.constants import UserRole
from apps.tenants.constants import ADMIN_ROLES, OWNER_ROLES
from apps.tenants.models import TenantMembership
from apps.warehouse.access.policies import WAREHOUSE_POLICIES
from apps.warehouse.constants import (
    AssignmentRole,
    CapacityUnit,
    LocationType,
    WarehouseType,
    WarehouseStatus,
)
from apps.warehouse.models import (
    Location,
    UserWarehouseAssignment,
    Warehouse,
    WarehouseCapacity,
    WarehouseSettings,
)
from apps.warehouse.services import (
    AssignmentLifecycleService,
    CapacityLifecycleService,
    LocationLifecycleService,
    SettingsUpdateService,
    WarehouseLifecycleService,
)


WAREHOUSE_FIXTURES = (
    {
        "slug": "main-distribution",
        "name": "Main Distribution Centre",
        "warehouse_type": WarehouseType.DISTRIBUTION,
        "city": "Nairobi",
        "state": "Nairobi County",
        "is_default": True,
    },
    {
        "slug": "westlands-branch",
        "name": "Westlands Branch Store",
        "warehouse_type": WarehouseType.STORE,
        "city": "Nairobi",
        "state": "Nairobi County",
        "is_default": False,
    },
)

LOCATION_FIXTURES = (
    {
        "slug": "receiving-bay",
        "name": "Receiving Bay",
        "location_type": LocationType.RECEIVING,
        "is_pickable": False,
        "is_receivable": True,
        "default_role": "receiving",
    },
    {
        "slug": "dispatch-bay",
        "name": "Dispatch Bay",
        "location_type": LocationType.DISPATCH,
        "is_pickable": True,
        "is_receivable": False,
        "default_role": "dispatch",
    },
    {
        "slug": "returns-area",
        "name": "Returns Inspection Area",
        "location_type": LocationType.RETURNS,
        "is_pickable": False,
        "is_receivable": True,
        "default_role": "returns",
    },
    {
        "slug": "quarantine-area",
        "name": "Quarantine Area",
        "location_type": LocationType.QUARANTINE,
        "is_pickable": False,
        "is_receivable": False,
        "default_role": "quarantine",
    },
    {
        "slug": "bulk-storage",
        "name": "Bulk Storage Zone",
        "location_type": LocationType.ZONE,
        "is_pickable": True,
        "is_receivable": True,
    },
)


def _warehouse_actor(*, user, tenant):
    membership = TenantMembership.objects.resolve_for(user, tenant)
    if membership is None:
        raise RuntimeError(
            f"Warehouse seeding requires an active tenant membership for {user.email}."
        )

    is_owner = membership.role in OWNER_ROLES or tenant.owner_id == user.pk
    is_admin = membership.role in ADMIN_ROLES or is_owner
    permissions = frozenset(
        permission
        for policy in WAREHOUSE_POLICIES
        if is_admin or not policy.requires_admin
        for permission in policy.required_permissions
    )
    return Actor(
        user_id=str(user.pk),
        tenant_id=str(tenant.pk),
        membership_id=str(membership.pk),
        email=user.email,
        user_type=user.user_type,
        role_codes=frozenset({membership.role}),
        permission_codes=permissions,
        is_tenant_owner=is_owner,
        is_tenant_admin=is_admin,
        is_superuser=user.is_superuser,
    )


def _ensure_warehouse(*, actor, tenant, fixture):
    warehouse = Warehouse.objects.for_tenant(tenant).filter(slug=fixture["slug"]).first()
    if warehouse is None:
        warehouse = WarehouseLifecycleService.create(
            actor,
            tenant=tenant,
            slug=fixture["slug"],
            name=fixture["name"],
            warehouse_type=fixture["warehouse_type"],
            description=f"{fixture['name']} for {tenant.name}.",
            address_line_1="Industrial Area",
            city=fixture["city"],
            state=fixture["state"],
            postal_code="00100",
            country=tenant.country,
            timezone=tenant.timezone,
            currency=tenant.currency,
            contact_name=tenant.owner.get_full_name(),
            email=tenant.contact_email,
        )

    if warehouse.status == WarehouseStatus.DRAFT:
        warehouse = WarehouseLifecycleService.activate(actor, warehouse=warehouse)
    elif warehouse.status == WarehouseStatus.INACTIVE:
        warehouse = WarehouseLifecycleService.activate(actor, warehouse=warehouse)
    elif warehouse.status == WarehouseStatus.SUSPENDED:
        warehouse = WarehouseLifecycleService.resume(actor, warehouse=warehouse)
    elif warehouse.status != WarehouseStatus.ACTIVE:
        raise RuntimeError(
            f"Seed warehouse '{warehouse.slug}' has unsupported status '{warehouse.status}'."
        )

    if fixture["is_default"] and not warehouse.is_default:
        WarehouseLifecycleService.set_default(actor, warehouse=warehouse)
    elif not fixture["is_default"] and warehouse.is_default:
        WarehouseLifecycleService.unset_default(actor, warehouse=warehouse)
    return warehouse


def _ensure_location(*, actor, warehouse, fixture, parent=None):
    location = Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(
        slug=fixture["slug"]
    ).first()
    if location is None:
        location = LocationLifecycleService.create(
            actor,
            warehouse=warehouse,
            code=f"{warehouse.code}-{fixture['slug'].replace('-', '').upper()}",
            slug=fixture["slug"],
            name=fixture["name"],
            location_type=fixture["location_type"],
            parent=parent,
            barcode=f"{warehouse.slug}-{fixture['slug']}",
            is_pickable=fixture["is_pickable"],
            is_receivable=fixture["is_receivable"],
        )

    default_role = fixture.get("default_role")
    if default_role:
        flag = f"is_default_{default_role}"
        if not getattr(location, flag):
            LocationLifecycleService.set_default(actor, location=location, flag=flag)
    return location


def _ensure_capacity(*, actor, warehouse, location, capacity, unit):
    existing = WarehouseCapacity.objects.for_tenant(warehouse.tenant).for_warehouse(
        warehouse
    ).filter(location=location, unit=unit, custom_unit="").first()
    if existing is None:
        return CapacityLifecycleService.create(
            actor,
            warehouse=warehouse,
            location=location,
            capacity=capacity,
            unit=unit,
            notes="Seeded operational capacity for browser testing.",
        )
    return existing


def _ensure_assignment(*, actor, warehouse, user, role, is_primary=False):
    assignment = UserWarehouseAssignment.objects.for_tenant(warehouse.tenant).for_warehouse(
        warehouse
    ).for_user(user).filter(status="active", is_deleted=False).first()
    if assignment is None:
        has_primary_assignment = UserWarehouseAssignment.objects.filter(
            user=user,
            status="active",
            is_primary=True,
            is_deleted=False,
        ).exists()
        return AssignmentLifecycleService.assign(
            actor,
            warehouse=warehouse,
            user=user,
            role=role,
            is_primary=is_primary and not has_primary_assignment,
            notes="Seeded assignment for browser testing.",
        )
    return assignment


def _tenant_member(tenant, role):
    membership = (
        TenantMembership.objects.for_tenant(tenant)
        .active()
        .filter(role=role)
        .select_related("user")
        .first()
    )
    if membership is None:
        raise RuntimeError(f"Tenant '{tenant.slug}' has no active member with role '{role}'.")
    return membership.user


def seed_warehouses(*, tenants, owners):
    warehouses_by_tenant = {}

    for tenant in tenants:
        actor = _warehouse_actor(user=owners[tenant.slug], tenant=tenant)
        tenant_warehouses = []
        for fixture in WAREHOUSE_FIXTURES:
            warehouse = _ensure_warehouse(actor=actor, tenant=tenant, fixture=fixture)
            settings = WarehouseSettings.objects.for_warehouse(warehouse).first()
            if settings is None:
                raise RuntimeError(
                    f"Warehouse '{warehouse.slug}' is missing its service-created settings."
                )

            locations = {}
            for location_fixture in LOCATION_FIXTURES:
                location = _ensure_location(
                    actor=actor,
                    warehouse=warehouse,
                    fixture=location_fixture,
                )
                locations[location_fixture["slug"]] = location

                default_role = location_fixture.get("default_role")
                if default_role and getattr(settings, f"default_{default_role}_location_id") != location.pk:
                    SettingsUpdateService.set_default_location(
                        actor,
                        settings=settings,
                        role=default_role,
                        location=location,
                    )

            bulk_storage = locations["bulk-storage"]
            _ensure_location(
                actor=actor,
                warehouse=warehouse,
                parent=bulk_storage,
                fixture={
                    "slug": "picking-bin",
                    "name": "Fast-Moving Picking Bin",
                    "location_type": LocationType.BIN,
                    "is_pickable": True,
                    "is_receivable": False,
                },
            )

            _ensure_capacity(
                actor=actor,
                warehouse=warehouse,
                location=None,
                capacity=25000,
                unit=CapacityUnit.UNIT,
            )
            _ensure_capacity(
                actor=actor,
                warehouse=warehouse,
                location=bulk_storage,
                capacity=600,
                unit=CapacityUnit.PALLET,
            )

            manager = _tenant_member(tenant, UserRole.WAREHOUSE_MANAGER)
            staff = _tenant_member(tenant, UserRole.WAREHOUSE_STAFF)
            operations_manager = _tenant_member(tenant, UserRole.OPERATIONS_MANAGER)
            _ensure_assignment(
                actor=actor,
                warehouse=warehouse,
                user=manager,
                role=AssignmentRole.MANAGER,
                is_primary=True,
            )
            _ensure_assignment(
                actor=actor,
                warehouse=warehouse,
                user=staff,
                role=AssignmentRole.OPERATOR,
            )
            _ensure_assignment(
                actor=actor,
                warehouse=warehouse,
                user=operations_manager,
                role=AssignmentRole.SUPERVISOR,
            )

            tenant_warehouses.append(warehouse)
        warehouses_by_tenant[tenant.slug] = tenant_warehouses

    return warehouses_by_tenant
