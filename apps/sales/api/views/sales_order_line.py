# apps/sales/api/views/sales_order_line.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.sales_order_line import SalesOrderLineFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.order import CanEditOrders, CanViewOrders
from apps.sales.api.serializers.sales_order_line import (
    SalesOrderLineCreateSerializer,
    SalesOrderLineDetailSerializer,
    SalesOrderLineListSerializer,
    SalesOrderLineReorderSerializer,
    SalesOrderLineUpdateSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.exceptions import OrderLineNotFound
from apps.sales.models import SalesOrderLine
from apps.sales.selectors.sales_order import SalesOrderSelector
from apps.sales.services.order.order_line_management import OrderLineManagementService

__all__ = ["SalesOrderLineViewSet"]


class SalesOrderLineViewSet(SalesBaseViewSet):
    queryset = SalesOrderLine.objects.none()
    serializer_class = SalesOrderLineDetailSerializer
    pagination_class = SalesPagination
    filterset_class = SalesOrderLineFilter
    lookup_field = "pk"

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewOrders()]
        return [CanEditOrders()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def _resolve_order(self, order_id):
        return SalesOrderSelector.get_order(actor=self._actor(), order_id=order_id)

    def list(self, request, *args, **kwargs):
        order_id = request.query_params.get("order_id")
        if not order_id:
            return Response({"detail": "order_id query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)
        order = self._resolve_order(order_id)
        qs = order.lines.active().with_full_detail()
        page = self.paginate_queryset(qs)
        serializer = SalesOrderLineListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None, *args, **kwargs):
        line = SalesOrderLine.objects.for_tenant(self._actor().tenant_id).active().with_full_detail().filter(pk=pk).first()
        if line is None:
            raise OrderLineNotFound("Sales order line not found.")
        return Response(SalesOrderLineDetailSerializer(line, context={"request": request}).data)

    def create(self, request, *args, **kwargs):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        order = self._resolve_order(order_id)
        serializer = SalesOrderLineCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        line = OrderLineManagementService.add_line(actor=self._actor(), order=order, payload=serializer.validated_data, request=request)
        return Response(SalesOrderLineDetailSerializer(line, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None, *args, **kwargs):
        line = SalesOrderLine.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if line is None:
            raise OrderLineNotFound("Sales order line not found.")
        serializer = SalesOrderLineUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        line = OrderLineManagementService.update_line(actor=self._actor(), line=line, payload=serializer.validated_data, request=request)
        return Response(SalesOrderLineDetailSerializer(line, context={"request": request}).data)

    def destroy(self, request, pk=None, *args, **kwargs):
        line = SalesOrderLine.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if line is None:
            raise OrderLineNotFound("Sales order line not found.")
        OrderLineManagementService.remove_line(actor=self._actor(), line=line, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["post"], url_path="reorder")
    def reorder(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        order = self._resolve_order(order_id)
        serializer = SalesOrderLineReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        OrderLineManagementService.reorder_lines(actor=self._actor(), order=order, ordered_ids=serializer.validated_data["line_ids"], request=request)
        return Response(SalesOrderLineListSerializer(order.lines.active(), many=True, context={"request": request}).data)