# apps/sales/api/views/reservation.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.reservation import ReservationFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.reservation import (
    CanCreateReservations,
    CanReleaseReservations,
    CanViewReservations,
)
from apps.sales.api.serializers.reservation import (
    ReservationCreateSerializer,
    ReservationDetailSerializer,
    ReservationListSerializer,
    ReservationReleaseSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import Reservation
from apps.sales.selectors.reservation import ReservationSelector
from apps.sales.services.reservation.reservation_creation import ReservationCreationService
from apps.sales.services.reservation.reservation_release import ReservationReleaseService

__all__ = ["ReservationViewSet"]


class ReservationViewSet(SalesBaseViewSet):
    queryset = Reservation.objects.none()
    serializer_class = ReservationDetailSerializer
    pagination_class = SalesPagination
    filterset_class = ReservationFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve", "expiring"}:
            return [CanViewReservations()]
        if self.action == "create":
            return [CanCreateReservations()]
        if self.action == "release":
            return [CanReleaseReservations()]
        return [CanViewReservations()]

    def get_throttles(self):
        if self.action in {"list", "retrieve", "expiring"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = ReservationSelector.list_reservations(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = ReservationListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        record = ReservationSelector.get_reservation(actor=self._actor(), reservation_id=pk)
        return Response(ReservationDetailSerializer(record, context={"request": request}).data)

    def create(self, request):
        serializer = ReservationCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        return Response(ReservationDetailSerializer(record, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, pk=None):
        record = ReservationSelector.get_reservation(actor=self._actor(), reservation_id=pk)
        serializer = ReservationReleaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = ReservationReleaseService.release_reservation(
            actor=self._actor(),
            reservation=record,
            quantity=serializer.validated_data.get("quantity"),
            reason=serializer.validated_data.get("reason", "manual_release"),
            request=request,
        )
        return Response(ReservationDetailSerializer(record, context={"request": request}).data)

    @action(detail=False, methods=["post"], url_path="reserve-order")
    def reserve_order(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"detail": "order_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        from apps.sales.selectors.sales_order import SalesOrderSelector
        order = SalesOrderSelector.get_order(actor=self._actor(), order_id=order_id)
        created = ReservationCreationService.reserve_order(actor=self._actor(), order=order, request=request)
        return Response(ReservationListSerializer(created, many=True, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path="expiring")
    def expiring(self, request):
        from django.utils import timezone
        moment = request.query_params.get("before") or timezone.now().isoformat()
        qs = ReservationSelector.get_expiring(actor=self._actor(), moment=moment)
        return Response(ReservationListSerializer(qs, many=True, context={"request": request}).data)