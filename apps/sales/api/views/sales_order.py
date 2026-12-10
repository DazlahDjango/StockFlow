# apps/sales/api/views/sales_order.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.sales_order import SalesOrderFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.order import (
    CanCancelOrders,
    CanCreateOrders,
    CanEditOrders,
    CanExportOrders,
    CanHoldOrders,
    CanReleaseOrders,
    CanViewOrders,
)
from apps.sales.api.serializers.sales_order import (
    SalesOrderCancelSerializer,
    SalesOrderCreateSerializer,
    SalesOrderDetailSerializer,
    SalesOrderHoldSerializer,
    SalesOrderListSerializer,
    SalesOrderUpdateSerializer,
)
from apps.sales.api.throttles import (
    SalesExportThrottle,
    SalesReadThrottle,
    SalesWriteThrottle,
)
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import SalesOrder
from apps.sales.selectors.sales_order import SalesOrderSelector
from apps.sales.services.order.order_cancellation import OrderCancellationService
from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.services.order.order_status_transition import OrderStatusTransitionService

__all__ = ["SalesOrderViewSet"]


class SalesOrderViewSet(SalesBaseViewSet):
    queryset = SalesOrder.objects.none()
    serializer_class = SalesOrderDetailSerializer
    pagination_class = SalesPagination
    filter_backends = ()
    filterset_class = SalesOrderFilter
    lookup_field = "pk"
    ordering_fields = ("created_at", "expected_dispatch_at", "priority", "total_amount")
    ordering = ("-created_at",)

    def get_permissions(self):
        if self.action in {"list", "retrieve", "pending_availability"}:
            return [CanViewOrders()]
        if self.action == "create":
            return [CanCreateOrders()]
        if self.action in {"update", "partial_update"}:
            return [CanEditOrders()]
        if self.action == "destroy":
            return [CanCancelOrders()]
        if self.action == "hold":
            return [CanHoldOrders()]
        if self.action == "release":
            return [CanReleaseOrders()]
        if self.action == "cancel":
            return [CanCancelOrders()]
        if self.action == "confirm":
            return [CanEditOrders()]
        if self.action == "export":
            return [CanExportOrders()]
        return [CanViewOrders()]

    def get_throttles(self):
        if self.action in {"list", "retrieve", "pending_availability"}:
            return [SalesReadThrottle()]
        if self.action in {"export"}:
            return [SalesExportThrottle()]
        return [SalesWriteThrottle()]

    def get_queryset(self):
        actor = self._actor()
        if actor is None or not getattr(actor, "tenant_id", None):
            return SalesOrder.objects.none()
        return SalesOrderSelector.list_orders(actor=actor, filters={})

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = SalesOrderSelector.list_orders(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = SalesOrderListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None, *args, **kwargs):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    def create(self, request, *args, **kwargs):
        serializer = SalesOrderCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None, *args, **kwargs):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderUpdateSerializer(order, data=request.data, context={"request": request}, partial=False)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    def partial_update(self, request, pk=None, *args, **kwargs):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderUpdateSerializer(order, data=request.data, context={"request": request}, partial=True)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    def destroy(self, request, pk=None, *args, **kwargs):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        OrderCancellationService.cancel_direct(
            actor=self._actor(),
            order=order,
            reason=serializer.validated_data.get("reason"),
            reason_details=serializer.validated_data.get("reason_details", ""),
            request=request,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="confirm")
    def confirm(self, request, pk=None):
        from apps.sales.services.order.order_confirmation import OrderConfirmationService
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        order = OrderConfirmationService.confirm(
            actor=self._actor(),
            order=order,
            request=request,
            skip_availability=bool(request.data.get("skip_availability", False)),
        )
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="hold")
    def hold(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderHoldSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = OrderStatusTransitionService.transition_to_on_hold(actor=self._actor(), order=order, request=request, reason=serializer.validated_data.get("reason", ""))
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, pk=None):
        from apps.sales.constants import SalesOrderStatus
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        order = OrderStatusTransitionService.transition(order=order, target=SalesOrderStatus.CONFIRMED, actor=self._actor(), request=request)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        OrderCancellationService.cancel_direct(
            actor=self._actor(),
            order=order,
            reason=serializer.validated_data.get("reason"),
            reason_details=serializer.validated_data.get("reason_details", ""),
            request=request,
        )
        order.refresh_from_db()
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="pending-availability")
    def pending_availability(self, request, pk=None):
        from apps.sales.services.availability.availability_query import AvailabilityQueryService
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        rows = AvailabilityQueryService.get_order_pending_availability(actor=self._actor(), order=order)
        return Response(rows)

    @action(detail=True, methods=["get"], url_path="allowed-transitions")
    def allowed_transitions(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        return Response({"transitions": list(OrderStatusTransitionService.get_allowed_transitions(order.status))})

    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request):
        qs = SalesOrderSelector.list_orders(actor=self._actor(), filters=request.query_params.dict())
        data = SalesOrderListSerializer(qs, many=True, context={"request": request}).data
        return Response({"count": len(data), "rows": data})