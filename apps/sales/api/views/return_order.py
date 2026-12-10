# apps/sales/api/views/return_order.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.return_order import ReturnOrderFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.return_order import (
    CanApproveReturns,
    CanReceiveReturns,
    CanRejectReturns,
    CanRequestReturns,
    CanRestockReturns,
    CanViewReturns,
    CanWriteOffReturns,
)
from apps.sales.api.serializers.return_order import (
    ReturnOrderCreateSerializer,
    ReturnOrderDecisionSerializer,
    ReturnOrderDetailSerializer,
    ReturnOrderListSerializer,
)
from apps.sales.api.serializers.return_order_line import ReturnOrderLineDispositionSerializer
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import ReturnOrder
from apps.sales.selectors.return_order import ReturnOrderSelector
from apps.sales.services import ReturnApprovalService
from apps.sales.services import ReturnReceiptService
from apps.sales.services import ReturnRequestService
from apps.sales.services import ReturnReversalService

__all__ = ["ReturnOrderViewSet"]


class ReturnOrderViewSet(SalesBaseViewSet):
    queryset = ReturnOrder.objects.none()
    serializer_class = ReturnOrderDetailSerializer
    pagination_class = SalesPagination
    filterset_class = ReturnOrderFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewReturns()]
        if self.action == "create":
            return [CanRequestReturns()]
        if self.action == "approve":
            return [CanApproveReturns()]
        if self.action == "reject":
            return [CanRejectReturns()]
        if self.action == "receive":
            return [CanReceiveReturns()]
        if self.action == "restock":
            return [CanRestockReturns()]
        if self.action == "write_off":
            return [CanWriteOffReturns()]
        if self.action in {"update_lines", "cancel", "submit_for_approval"}:
            return [CanRequestReturns()]
        if self.action in {"set_line_disposition", "set_bulk_disposition"}:
            return [CanApproveReturns()]
        if self.action == "reverse":
            return [CanApproveReturns()]
        return [CanViewReturns()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = ReturnOrderSelector.list_returns(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = ReturnOrderListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        serializer = ReturnOrderCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        record = ReturnRequestService.request_return(
            actor=self._actor(),
            order_id=serializer.validated_data["order_id"],
            lines=serializer.validated_data["lines"],
            dispatch_id=serializer.validated_data.get("dispatch_id"),
            warehouse_id=serializer.validated_data.get("warehouse_id"),
            reason=serializer.validated_data["reason"],
            reason_details=serializer.validated_data.get("reason_details", ""),
            notes=serializer.validated_data.get("notes", ""),
            request=request,
        )
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="update-lines")
    def update_lines(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        payload = request.data.get("lines") or []
        record = ReturnRequestService.update_return_lines(actor=self._actor(), return_order=record, lines=payload, request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="submit")
    def submit_for_approval(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnApprovalService.submit_for_approval(actor=self._actor(), return_order=record, request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        serializer = ReturnOrderDecisionSerializer(data={"action": "approve", **request.data})
        serializer.is_valid(raise_exception=True)
        record = ReturnApprovalService.approve(actor=self._actor(), return_order=record, notes=serializer.validated_data.get("notes", ""), request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        serializer = ReturnOrderDecisionSerializer(data={"action": "reject", **request.data})
        serializer.is_valid(raise_exception=True)
        record = ReturnApprovalService.reject(actor=self._actor(), return_order=record, reason=serializer.validated_data["reason"], request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="receive")
    def receive(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnReceiptService.receive(actor=self._actor(), return_order=record, notes=request.data.get("notes", ""), request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="line-received")
    def record_line_received(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        line_id = request.data.get("line_id")
        if not line_id:
            return Response({"detail": "line_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        line = record.lines.active().filter(pk=line_id).first()
        if line is None:
            return Response({"detail": "Return line not found."}, status=status.HTTP_404_NOT_FOUND)
        ReturnReceiptService.record_line_received(
            actor=self._actor(),
            return_order=record,
            line=line,
            received_quantity=request.data.get("quantity"),
            notes=request.data.get("notes", ""),
            request=request,
        )
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="complete-inspection")
    def complete_inspection(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnReceiptService.complete_inspection(actor=self._actor(), return_order=record, request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="line-disposition")
    def set_line_disposition(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        line_id = request.data.get("line_id")
        if not line_id:
            return Response({"detail": "line_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        line = record.lines.active().filter(pk=line_id).first()
        if line is None:
            return Response({"detail": "Return line not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ReturnOrderLineDispositionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ReturnApprovalService.set_line_disposition(
            actor=self._actor(),
            return_order=record,
            line=line,
            disposition=serializer.validated_data["disposition"],
            notes=serializer.validated_data.get("notes", ""),
            request=request,
        )
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="bulk-disposition")
    def set_bulk_disposition(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnApprovalService.set_bulk_disposition(actor=self._actor(), return_order=record, dispositions=request.data.get("dispositions") or {}, request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="restock")
    def restock(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnReversalService.restock(actor=self._actor(), return_order=record, request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="write-off")
    def write_off(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnReversalService.write_off(actor=self._actor(), return_order=record, reason=request.data.get("reason", ""), request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnRequestService.cancel_return(actor=self._actor(), return_order=record, reason=request.data.get("reason", ""), request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reverse")
    def reverse(self, request, pk=None):
        record = ReturnOrderSelector.get_return(actor=self._actor(), return_id=pk)
        record = ReturnReversalService.reverse_return(actor=self._actor(), return_order=record, reason=request.data.get("reason", ""), request=request)
        return Response(ReturnOrderDetailSerializer(record, context={"request": request}).data)