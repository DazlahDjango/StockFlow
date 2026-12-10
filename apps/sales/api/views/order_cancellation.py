# apps/sales/api/views/order_cancellation.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.permissions.order import CanCancelOrders, CanViewOrders
from apps.sales.api.serializers.cancellation import (
    CancellationDetailSerializer,
    CancellationListSerializer,
    CancellationRejectSerializer,
    CancellationRequestSerializer,
)
from apps.sales.api.serializers.sales_order import SalesOrderDetailSerializer
from apps.sales.api.throttles import SalesSensitiveThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import Cancellation
from apps.sales.selectors.sales_order import SalesOrderSelector
from apps.sales.services.order.order_cancellation import OrderCancellationService

__all__ = ["OrderCancellationViewSet"]


class OrderCancellationViewSet(SalesBaseViewSet):
    queryset = Cancellation.objects.none()
    serializer_class = CancellationDetailSerializer

    def get_permissions(self):
        return [CanCancelOrders()]

    def get_throttles(self):
        return [SalesSensitiveThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = Cancellation.objects.for_tenant(self._actor().tenant_id).active().filter(order_id=request.query_params.get("order_id")) if request.query_params.get("order_id") else Cancellation.objects.for_tenant(self._actor().tenant_id).active()
        return Response(CancellationListSerializer(qs, many=True, context={"request": request}).data)

    def retrieve(self, request, pk=None):
        record = Cancellation.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if record is None:
            return Response({"detail": "Cancellation not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(CancellationDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        serializer = CancellationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=serializer.validated_data["order_id"])
        record = OrderCancellationService.request_cancellation(
            actor=self._actor(),
            order=order,
            reason=serializer.validated_data["reason"],
            reason_details=serializer.validated_data.get("reason_details", ""),
            request=request,
        )
        return Response(CancellationDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        record = Cancellation.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if record is None:
            return Response({"detail": "Cancellation not found."}, status=status.HTTP_404_NOT_FOUND)
        record = OrderCancellationService.approve_cancellation(actor=self._actor(), cancellation=record, request=request, notes=request.data.get("notes", ""))
        return Response(CancellationDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        record = Cancellation.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if record is None:
            return Response({"detail": "Cancellation not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = CancellationRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = OrderCancellationService.reject_cancellation(actor=self._actor(), cancellation=record, reason=serializer.validated_data["reason"], request=request)
        return Response(CancellationDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="order")
    def order(self, request, pk=None):
        record = Cancellation.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if record is None:
            return Response({"detail": "Cancellation not found."}, status=status.HTTP_404_NOT_FOUND)
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=record.order_id)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)