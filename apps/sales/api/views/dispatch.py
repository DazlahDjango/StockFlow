# apps/sales/api/views/dispatch.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.dispatch import DispatchFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.dispatch import (
    CanCancelDispatches,
    CanConfirmDispatches,
    CanCreateDispatches,
    CanViewDispatches,
)
from apps.sales.api.serializers.dispatch import (
    DispatchCancelSerializer,
    DispatchCreateSerializer,
    DispatchDetailSerializer,
    DispatchFailSerializer,
    DispatchListSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import Dispatch
from apps.sales.selectors.dispatch import DispatchSelector
from apps.sales.selectors.fulfilment import FulfilmentSelector
from apps.sales.services.fulfilment.dispatch import DispatchService

__all__ = ["DispatchViewSet"]


class DispatchViewSet(SalesBaseViewSet):
    queryset = Dispatch.objects.none()
    serializer_class = DispatchDetailSerializer
    pagination_class = SalesPagination
    filterset_class = DispatchFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewDispatches()]
        if self.action in {"create"}:
            return [CanCreateDispatches()]
        if self.action in {"mark_ready", "mark_in_transit", "mark_delivered", "mark_failed"}:
            return [CanConfirmDispatches()]
        if self.action in {"cancel"}:
            return [CanCancelDispatches()]
        return [CanViewDispatches()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = DispatchSelector.list_dispatches(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = DispatchListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        serializer = DispatchCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        fulfilment = FulfilmentSelector.get_fulfilment(actor=self._actor(), fulfilment_id=serializer.validated_data["fulfilment_id"])
        record = DispatchService.create_dispatch(
            actor=self._actor(),
            fulfilment=fulfilment,
            request=request,
            carrier=serializer.validated_data.get("carrier", ""),
            tracking_number=serializer.validated_data.get("tracking_number", ""),
            expected_delivery_at=serializer.validated_data.get("expected_delivery_at"),
            shipped_to=serializer.validated_data.get("shipped_to"),
        )
        return Response(DispatchDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="ready")
    def mark_ready(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        record = DispatchService.mark_ready(actor=self._actor(), dispatch=record, request=request)
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="in-transit")
    def mark_in_transit(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        record = DispatchService.mark_in_transit(actor=self._actor(), dispatch=record, request=request)
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="delivered")
    def mark_delivered(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        record = DispatchService.mark_delivered(actor=self._actor(), dispatch=record, request=request, notes=request.data.get("notes", ""))
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="failed")
    def mark_failed(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        serializer = DispatchFailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = DispatchService.mark_failed(actor=self._actor(), dispatch=record, reason=serializer.validated_data["reason"], request=request)
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        record = DispatchSelector.get_dispatch(actor=self._actor(), dispatch_id=pk)
        serializer = DispatchCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = DispatchService.cancel_dispatch(actor=self._actor(), dispatch=record, reason=serializer.validated_data["reason"], request=request)
        return Response(DispatchDetailSerializer(record, context={"request": request}).data)