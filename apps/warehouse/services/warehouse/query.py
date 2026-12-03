from apps.warehouse.access.assertions import WarehouseAssertions
from apps.warehouse.exceptions import WarehouseNotFoundError
from apps.warehouse.models import Warehouse
from apps.warehouse.querysets.warehouse import WarehouseQuerySet


class WarehouseQueryService:
    @staticmethod
    def get(actor, *, tenant, warehouse_id, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = Warehouse.all_objects if include_deleted else Warehouse.objects
        try:
            warehouse = qs.for_tenant(tenant).filter(pk=warehouse_id).first()
        except (ValueError, TypeError):
            warehouse = None
        if warehouse is None:
            raise WarehouseNotFoundError(details={"warehouse_id": str(warehouse_id)})
        return warehouse

    @staticmethod
    def get_by_code(actor, *, tenant, code, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = Warehouse.all_objects if include_deleted else Warehouse.objects
        warehouse = qs.for_tenant(tenant).by_code(code).first()
        if warehouse is None:
            raise WarehouseNotFoundError(details={"code": code})
        return warehouse

    @staticmethod
    def list(actor, *, tenant, status=None, warehouse_type=None, visibility=None, search=None, include_deleted=False):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        qs = Warehouse.all_objects if include_deleted else Warehouse.objects
        qs = qs.for_tenant(tenant)
        if status is not None:
            qs = qs.for_status(status)
        if warehouse_type is not None:
            qs = qs.for_type(warehouse_type)
        if visibility is not None:
            qs = qs.for_visibility(visibility)
        if search is not None:
            qs = qs.search(search)
        return qs.detailed().newest_first()

    @staticmethod
    def list_assigned_to_actor(actor, *, tenant):
        WarehouseAssertions.assert_policy(actor, "warehouse.warehouse.view")
        WarehouseAssertions.assert_tenant(actor, tenant.pk)
        return Warehouse.objects.for_tenant(tenant).for_assigned_user(actor.user).active().detailed()

    @staticmethod
    def default_for_tenant(tenant):
        if tenant is None:
            return None
        return Warehouse.objects.for_tenant(tenant).filter(is_default=True, is_deleted=False).first()

    @staticmethod
    def count_by_status(tenant):
        from django.db.models import Count
        if tenant is None:
            return {}
        rows = Warehouse.objects.for_tenant(tenant).values("status").annotate(total=Count("id"))
        return {row["status"]: row["total"] for row in rows}