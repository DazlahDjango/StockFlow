import factory
from factory.django import DjangoModelFactory

from apps.accounts.models import User
from apps.tenants.models import Tenant, TenantMembership
from apps.warehouse.constants import AssignmentRole, AssignmentStatus, CapacityUnit, LocationStatus, LocationType, WarehouseStatus, WarehouseType, WarehouseVisibility
from apps.warehouse.models import Location, UserWarehouseAssignment, Warehouse, WarehouseCapacity, WarehouseSettings


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
        django_get_or_create = ("email",)

    email = factory.Sequence(lambda n: f"warehouse-user{n}@test.local")
    username = factory.Sequence(lambda n: f"warehouse_user_{n}")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_active = True
    is_email_verified = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        password = kwargs.pop("password", None)
        user = model_class(*args, **kwargs)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user


class TenantFactory(DjangoModelFactory):
    class Meta:
        model = Tenant

    slug = factory.Sequence(lambda n: f"warehouse-tenant-{n}")
    name = factory.Faker("company")
    owner = factory.SubFactory(UserFactory)
    status = "active"
    country = "KE"
    currency = "KES"
    timezone = "Africa/Nairobi"


class TenantMembershipFactory(DjangoModelFactory):
    class Meta:
        model = TenantMembership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = "tenant_admin"
    status = "active"
    is_active = True


class WarehouseFactory(DjangoModelFactory):
    class Meta:
        model = Warehouse

    tenant = factory.SubFactory(TenantFactory)
    code = factory.Sequence(lambda n: f"WH-{n:04d}")
    slug = factory.Sequence(lambda n: f"warehouse-{n}")
    name = factory.Sequence(lambda n: f"Warehouse {n}")
    description = ""
    warehouse_type = WarehouseType.STANDARD
    status = WarehouseStatus.ACTIVE
    visibility = WarehouseVisibility.TENANT
    address_line_1 = ""
    address_line_2 = ""
    city = ""
    state = ""
    postal_code = ""
    country = "KE"
    phone = ""
    email = ""
    contact_name = ""
    timezone = "Africa/Nairobi"
    currency = "KES"
    metadata = factory.LazyFunction(dict)


class WarehouseSettingsFactory(DjangoModelFactory):
    class Meta:
        model = WarehouseSettings

    tenant = factory.LazyAttribute(lambda o: o.warehouse.tenant)
    warehouse = factory.SubFactory(WarehouseFactory)
    allow_negative_stock = False
    require_location_on_movement = True
    require_bin_on_movement = False
    require_assignment_for_operations = True


class LocationFactory(DjangoModelFactory):
    class Meta:
        model = Location

    tenant = factory.LazyAttribute(lambda o: o.warehouse.tenant)
    warehouse = factory.SubFactory(WarehouseFactory)
    parent = None
    code = factory.Sequence(lambda n: f"LOC-{n:04d}")
    slug = factory.Sequence(lambda n: f"location-{n}")
    name = factory.Sequence(lambda n: f"Location {n}")
    description = ""
    location_type = LocationType.BIN
    status = LocationStatus.ACTIVE
    path = factory.LazyAttribute(lambda o: o.code)
    depth = 0
    sort_order = 0
    barcode = ""
    is_pickable = True
    is_receivable = True
    metadata = factory.LazyFunction(dict)


class AssignmentFactory(DjangoModelFactory):
    class Meta:
        model = UserWarehouseAssignment

    tenant = factory.LazyAttribute(lambda o: o.warehouse.tenant)
    warehouse = factory.SubFactory(WarehouseFactory)
    user = factory.SubFactory(UserFactory)
    role = AssignmentRole.OPERATOR
    status = AssignmentStatus.ACTIVE
    is_primary = False
    notes = ""


class CapacityFactory(DjangoModelFactory):
    class Meta:
        model = WarehouseCapacity

    tenant = factory.LazyAttribute(lambda o: o.warehouse.tenant)
    warehouse = factory.SubFactory(WarehouseFactory)
    location = None
    unit = CapacityUnit.UNIT
    custom_unit = ""
    capacity = 1000
    used = 0
    is_enabled = True
    notes = ""
    metadata = factory.LazyFunction(dict)