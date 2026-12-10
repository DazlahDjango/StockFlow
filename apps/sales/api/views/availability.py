# apps/sales/api/views/availability.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.permissions.order import CanViewOrders
from apps.sales.api.throttles import SalesReadThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.availability.availability_query import AvailabilityQueryService
from apps.sales.services.integration.inventory_availability import InventoryAvailabilityIntegration

__all__ = ["AvailabilityViewSet"]


class AvailabilityViewSet(SalesBaseViewSet):
    def get_permissions(self):
        return [CanViewOrders()]

    def get_throttles(self):
        return [SalesReadThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    @action(detail=False, methods=["get"], url_path="product/(?P<product_id>[^/.]+)")
    def product(self, request, product_id=None):
        warehouse_id = request.query_params.get("warehouse_id")
        data = AvailabilityQueryService.get_product_availability(actor=self._actor(), product_id=product_id, warehouse_id=warehouse_id)
        return Response(data)

    @action(detail=False, methods=["get"], url_path="warehouse/(?P<warehouse_id>[^/.]+)")
    def warehouse(self, request, warehouse_id=None):
        return Response(AvailabilityQueryService.get_warehouse_availability(actor=self._actor(), warehouse_id=warehouse_id))

    @action(detail=False, methods=["post"], url_path="bulk")
    def bulk(self, request):
        product_ids = request.data.get("product_ids") or []
        warehouse_id = request.data.get("warehouse_id")
        if not product_ids:
            return Response({"detail": "product_ids is required."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(AvailabilityQueryService.get_bulk_availability(actor=self._actor(), product_ids=product_ids, warehouse_id=warehouse_id))

    @action(detail=False, methods=["post"], url_path="check")
    def check(self, request):
        product_id = request.data.get("product_id")
        quantity = request.data.get("quantity")
        warehouse_id = request.data.get("warehouse_id")
        if product_id is None or quantity is None:
            return Response({"detail": "product_id and quantity are required."}, status=status.HTTP_400_BAD_REQUEST)
        checker = AvailabilityChecker(actor=self._actor())
        return Response(checker.check_product(product_id=product_id, requested_quantity=quantity, warehouse_id=warehouse_id))

    @action(detail=False, methods=["get"], url_path="inventory-snapshot/(?P<product_id>[^/.]+)")
    def inventory_snapshot(self, request, product_id=None):
        warehouse_id = request.query_params.get("warehouse_id")
        tenant = getattr(request, "tenant", None)
        snapshot = InventoryAvailabilityIntegration.get_product_snapshot(tenant=tenant, product=product_id, warehouse=warehouse_id)
        return Response(snapshot)