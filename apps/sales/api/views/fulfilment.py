# apps/sales/api/views/fulfilment.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.fulfilment import FulfilmentFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.fulfilment import (
    CanPackFulfilments,
    CanPickFulfilments,
    CanViewFulfilments,
)
from apps.sales.api.serializers.fulfilment import (
    FulfilmentDetailSerializer,
    FulfilmentListSerializer,
    FulfilmentPackSerializer,
    FulfilmentPickSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import Fulfilment
from apps.sales.selectors.fulfilment import FulfilmentSelector
from apps.sales.services.fulfilment.fulfilment_reversal import FulfilmentReversalService
from apps.sales.services.fulfilment.fulfilment_state import FulfilmentStateService
from apps.sales.services.fulfilment.packing import PackingService
from apps.sales.services.fulfilment.picking import PickingService

__all__ = ["FulfilmentViewSet"]


class FulfilmentViewSet(SalesBaseViewSet):
    queryset = Fulfilment.objects.none()
    serializer_class = FulfilmentDetailSerializer
    pagination_class = SalesPagination
    filterset_class = FulfilmentFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewFulfilments()]
        if self.action in {"start_picking", "record_pick", "complete_picking", "cancel_picking"}:
            return [CanPickFulfilments()]
        if self.action in {"start_packing", "record_pack", "complete_packing", "mark_ready_for_dispatch", "fail_packing"}:
            return [CanPackFulfilments()]
        if self.action in {"cancel", "fail", "reverse", "reopen"}:
            return [CanViewFulfilments()]
        return [CanViewFulfilments()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = FulfilmentSelector.list_fulfilments(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = FulfilmentListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        from apps.sales.selectors.sales_order import SalesOrderSelector
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=order_id)
        record = FulfilmentStateService.create_fulfilment(actor=self._actor(), order=order, warehouse_id=request.data.get("warehouse_id"), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="pick/start")
    def start_picking(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PickingService.start_picking(actor=self._actor(), fulfilment=record, request=request, assigned_to_id=request.data.get("assigned_to_id"))
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pick/record")
    def record_pick(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        serializer = FulfilmentPickSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = PickingService.record_pick(actor=self._actor(), fulfilment=record, picked_quantity=serializer.validated_data["quantity"], request=request, notes=serializer.validated_data.get("notes", ""))
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pick/complete")
    def complete_picking(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PickingService.complete_picking(actor=self._actor(), fulfilment=record, request=request, notes=request.data.get("notes", ""))
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pick/cancel")
    def cancel_picking(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PickingService.cancel_picking(actor=self._actor(), fulfilment=record, reason=request.data.get("reason", ""), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pack/start")
    def start_packing(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PackingService.start_packing(actor=self._actor(), fulfilment=record, request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pack/record")
    def record_pack(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        serializer = FulfilmentPackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = PackingService.record_pack(actor=self._actor(), fulfilment=record, packed_quantity=serializer.validated_data["quantity"], request=request, notes=serializer.validated_data.get("notes", ""))
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pack/complete")
    def complete_packing(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PackingService.complete_packing(actor=self._actor(), fulfilment=record, request=request, notes=request.data.get("notes", ""))
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pack/ready")
    def mark_ready_for_dispatch(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PackingService.mark_ready_for_dispatch(actor=self._actor(), fulfilment=record, request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="pack/fail")
    def fail_packing(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = PackingService.fail_packing(actor=self._actor(), fulfilment=record, reason=request.data.get("reason", ""), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = FulfilmentReversalService.cancel_fulfilment(actor=self._actor(), fulfilment=record, reason=request.data.get("reason", ""), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="fail")
    def fail(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = FulfilmentReversalService.fail_fulfilment(actor=self._actor(), fulfilment=record, reason=request.data.get("reason", ""), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reverse")
    def reverse(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = FulfilmentReversalService.reverse_fulfilment(actor=self._actor(), fulfilment=record, reason=request.data.get("reason", ""), request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="reopen")
    def reopen(self, request, pk=None):
        record = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=pk)
        record = FulfilmentReversalService.reopen_fulfilment(actor=self._actor(), fulfilment=record, request=request)
        return Response(FulfilmentDetailSerializer(record, context={"request": request}).data)