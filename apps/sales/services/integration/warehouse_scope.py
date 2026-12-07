# apps/sales/services/integration/warehouse_scope.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.exceptions import (
    WarehouseIntegrationError,
    WarehouseScopeViolation,
)

__all__ = ["WarehouseScopeIntegration"]


class WarehouseScopeIntegration:
    @staticmethod
    def resolve_warehouse(*, tenant_id, warehouse_id):
        if not warehouse_id:
            return None
        try:
            from apps.warehouse.models import Warehouse
            return Warehouse.objects.for_tenant(tenant_id).active().filter(pk=warehouse_id).first()
        except Exception as exc:
            raise WarehouseIntegrationError("Failed to resolve warehouse.", details={"reason": str(exc)}) from exc

    @staticmethod
    def assert_warehouse_in_tenant(*, actor, warehouse):
        if warehouse is None:
            raise WarehouseScopeViolation("Warehouse is required.")
        try:
            SalesAssertions.assert_warehouse_in_tenant(actor, warehouse)
        except Exception as exc:
            raise WarehouseScopeViolation(str(exc)) from exc
        return warehouse

    @staticmethod
    def assert_actor_scoped_to_warehouse(*, actor, warehouse):
        if warehouse is None:
            raise WarehouseScopeViolation("Warehouse is required.")
        try:
            SalesAssertions.assert_warehouse_scope(actor, warehouse)
        except Exception as exc:
            raise WarehouseScopeViolation(str(exc)) from exc
        return warehouse

    @staticmethod
    def assert_order_warehouse_scope(*, actor, order):
        if order is None or order.warehouse is None:
            return order
        WarehouseScopeIntegration.assert_warehouse_in_tenant(actor=actor, warehouse=order.warehouse)
        WarehouseScopeIntegration.assert_actor_scoped_to_warehouse(actor=actor, warehouse=order.warehouse)
        return order

    @staticmethod
    def assert_fulfilment_warehouse_scope(*, actor, fulfilment):
        if fulfilment is None or fulfilment.warehouse is None:
            return fulfilment
        WarehouseScopeIntegration.assert_warehouse_in_tenant(actor=actor, warehouse=fulfilment.warehouse)
        WarehouseScopeIntegration.assert_actor_scoped_to_warehouse(actor=actor, warehouse=fulfilment.warehouse)
        return fulfilment

    @staticmethod
    def assert_dispatch_warehouse_scope(*, actor, dispatch):
        if dispatch is None or dispatch.warehouse is None:
            return dispatch
        WarehouseScopeIntegration.assert_warehouse_in_tenant(actor=actor, warehouse=dispatch.warehouse)
        WarehouseScopeIntegration.assert_actor_scoped_to_warehouse(actor=actor, warehouse=dispatch.warehouse)
        return dispatch

    @staticmethod
    def assert_return_warehouse_scope(*, actor, return_order):
        if return_order is None or return_order.warehouse is None:
            return return_order
        WarehouseScopeIntegration.assert_warehouse_in_tenant(actor=actor, warehouse=return_order.warehouse)
        WarehouseScopeIntegration.assert_actor_scoped_to_warehouse(actor=actor, warehouse=return_order.warehouse)
        return return_order

    @staticmethod
    def filter_warehouses_for_actor(*, actor, warehouse_ids):
        if not warehouse_ids:
            return []
        actor_scoped = getattr(actor, "warehouse_ids", None)
        if not actor_scoped:
            return list(warehouse_ids)
        return [wid for wid in warehouse_ids if wid in actor_scoped]