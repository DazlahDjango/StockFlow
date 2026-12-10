# apps/sales/api/views/order_approval.py

from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.api.permissions.order import (
    CanApproveOrders,
    CanRejectOrders,
    CanSubmitOrders,
    CanViewOrders,
)
from apps.sales.api.serializers.sales_order import (
    SalesOrderApprovalDecisionSerializer,
    SalesOrderDetailSerializer,
)
from apps.sales.api.throttles import SalesSensitiveThrottle
from apps.sales.models import SalesOrder
from apps.sales.selectors.sales_order import SalesOrderSelector
from apps.sales.services.order.order_approval import OrderApprovalService

__all__ = ["OrderApprovalViewSet"]


class OrderApprovalViewSet(SalesBaseViewSet):
    queryset = SalesOrder.objects.none()
    serializer_class = SalesOrderDetailSerializer

    def get_permissions(self):
        if self.action in {"pending"}:
            return [CanViewOrders()]
        if self.action in {"submit", "withdraw"}:
            return [CanSubmitOrders()]
        if self.action in {"approve"}:
            return [CanApproveOrders()]
        if self.action in {"reject"}:
            return [CanRejectOrders()]
        if self.action in {"escalate"}:
            return [CanApproveOrders()]
        return [CanViewOrders()]

    def get_throttles(self):
        return [SalesSensitiveThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    @action(detail=False, methods=["get"], url_path="pending")
    def pending(self, request):
        qs = SalesOrderSelector.get_pending_approval(actor=self._actor())
        return Response(SalesOrderDetailSerializer(qs, many=True, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="submit")
    def submit(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        order = OrderApprovalService.submit_for_approval(actor=self._actor(), order=order, request=request)
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderApprovalDecisionSerializer(data={"action": "approve", **request.data})
        serializer.is_valid(raise_exception=True)
        order = OrderApprovalService.approve(actor=self._actor(), order=order, request=request, notes=serializer.validated_data.get("notes", ""))
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderApprovalDecisionSerializer(data={"action": "reject", **request.data})
        serializer.is_valid(raise_exception=True)
        order = OrderApprovalService.reject(actor=self._actor(), order=order, request=request, reason=serializer.validated_data["reason"])
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="escalate")
    def escalate(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderApprovalDecisionSerializer(data={"action": "escalate", **request.data})
        serializer.is_valid(raise_exception=True)
        order = OrderApprovalService.escalate(actor=self._actor(), order=order, request=request, reason=serializer.validated_data.get("reason", ""))
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="withdraw")
    def withdraw(self, request, pk=None):
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=pk)
        serializer = SalesOrderApprovalDecisionSerializer(data={"action": "withdraw", **request.data})
        serializer.is_valid(raise_exception=True)
        order = OrderApprovalService.withdraw(actor=self._actor(), order=order, request=request, reason=serializer.validated_data.get("reason", ""))
        return Response(SalesOrderDetailSerializer(order, context={"request": request}).data)