# apps/sales/api/views/order_confirmation.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.permissions.order import CanEditOrders, CanViewOrders
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.api.serializers.sales_order import SalesOrderDetailSerializer
from apps.sales.api.throttles import SalesWriteThrottle
from apps.sales.models import SalesOrder
from apps.sales.selectors.sales_order import SalesOrderSelector
from apps.sales.services.order.order_confirmation import OrderConfirmationService

__all__ = ["OrderConfirmationViewSet"]


class OrderConfirmationViewSet(SalesBaseViewSet):
    queryset = SalesOrder.objects.none()
    serializer_class = SalesOrderDetailSerializer

    def get_permissions(self):
        if self.action in {"readiness"}:
            return [CanViewOrders()]
        return [CanEditOrders()]

    def get_throttles(self):
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    @action(detail=True, methods=["post"], url_path="confirm")
    def confirm(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        skip_availability = bool(request.data.get("skip_availability", False))
        order = OrderConfirmationService.confirm(actor=self._actor(), order=order, request=request, skip_availability=skip_availability)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["get"], url_path="readiness")
    def readiness(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        OrderConfirmationService.validate_confirmation_readiness(actor=self._actor(), order=order)
        return Response({"ready": True})

    @action(detail=True, methods=["post"], url_path="auto-confirm")
    def auto_confirm(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        order = OrderConfirmationService.auto_confirm_after_approval(actor=self._actor(), order=order, request=request)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)