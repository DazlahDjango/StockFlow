from django.db import models
from django.db.models import Q

from apps.warehouse.constants import AssignmentStatus, LocationStatus, WarehouseStatus


class WarehouseScopedQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)

    def for_warehouses(self, warehouses):
        if not warehouses:
            return self.none()
        return self.filter(warehouse__in=warehouses)

    def for_tenant_and_warehouse(self, tenant, warehouse):
        if tenant is None or warehouse is None:
            return self.none()
        return self.filter(tenant=tenant, warehouse=warehouse)

    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def with_deleted(self):
        return self.all()

    def newest_first(self):
        return self.order_by("-created_at")

    def oldest_first(self):
        return self.order_by("created_at")


class WarehouseRootQuerySet(WarehouseScopedQuerySet):
    def active(self):
        return self.filter(is_deleted=False, status=WarehouseStatus.ACTIVE)

    def draft(self):
        return self.filter(is_deleted=False, status=WarehouseStatus.DRAFT)

    def inactive(self):
        return self.filter(is_deleted=False, status=WarehouseStatus.INACTIVE)

    def suspended(self):
        return self.filter(is_deleted=False, status=WarehouseStatus.SUSPENDED)

    def archived(self):
        return self.filter(is_deleted=False, status=WarehouseStatus.ARCHIVED)

    def operational(self):
        return self.filter(is_deleted=False, status__in=[WarehouseStatus.ACTIVE, WarehouseStatus.INACTIVE])

    def for_status(self, status):
        if not status:
            return self
        return self.filter(status=status)

    def for_type(self, warehouse_type):
        if not warehouse_type:
            return self
        return self.filter(warehouse_type=warehouse_type)

    def for_visibility(self, visibility):
        if not visibility:
            return self
        return self.filter(visibility=visibility)

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(slug__icontains=term))

    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)


class LocationScopedQuerySet(WarehouseScopedQuerySet):
    def active(self):
        return self.filter(is_deleted=False, status=LocationStatus.ACTIVE)

    def inactive(self):
        return self.filter(is_deleted=False, status=LocationStatus.INACTIVE)

    def blocked(self):
        return self.filter(is_deleted=False, status=LocationStatus.BLOCKED)

    def archived(self):
        return self.filter(is_deleted=False, status=LocationStatus.ARCHIVED)

    def operational(self):
        return self.filter(is_deleted=False, status__in=[LocationStatus.ACTIVE, LocationStatus.INACTIVE])

    def for_status(self, status):
        if not status:
            return self
        return self.filter(status=status)

    def for_type(self, location_type):
        if not location_type:
            return self
        return self.filter(location_type=location_type)

    def roots(self):
        return self.filter(parent__isnull=True)

    def children_of(self, parent):
        if parent is None:
            return self.none()
        return self.filter(parent=parent)

    def descendants_of(self, parent):
        if parent is None:
            return self.none()
        return self.filter(path__startswith=f"{parent.path}/")

    def with_path_prefix(self, prefix):
        if not prefix:
            return self.none()
        return self.filter(path__startswith=prefix)

    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)

    def by_barcode(self, barcode):
        if not barcode:
            return self.none()
        return self.filter(barcode=barcode)

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(code__icontains=term) | Q(name__icontains=term) | Q(barcode__icontains=term))


class AssignmentScopedQuerySet(WarehouseScopedQuerySet):
    def active(self):
        return self.filter(is_deleted=False, status=AssignmentStatus.ACTIVE)

    def suspended(self):
        return self.filter(is_deleted=False, status=AssignmentStatus.SUSPENDED)

    def revoked(self):
        return self.filter(is_deleted=False, status=AssignmentStatus.REVOKED)

    def for_status(self, status):
        if not status:
            return self
        return self.filter(status=status)

    def for_user(self, user):
        if user is None:
            return self.none()
        return self.filter(user=user)

    def for_role(self, role):
        if not role:
            return self
        return self.filter(role=role)

    def for_tenant_and_user(self, tenant, user):
        if tenant is None or user is None:
            return self.none()
        return self.filter(tenant=tenant, user=user)


class SettingsScopedQuerySet(WarehouseScopedQuerySet):
    def for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse)


class CapacityScopedQuerySet(WarehouseScopedQuerySet):
    def for_location(self, location):
        if location is None:
            return self.none()
        return self.filter(location=location)

    def for_warehouse_level(self):
        return self.filter(location__isnull=True)

    def for_location_level(self):
        return self.filter(location__isnull=False)