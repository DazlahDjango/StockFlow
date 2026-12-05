from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockReservationFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.serializers import StockReservationCreateSerializer, StockReservationSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockReservation
from apps.inventory.services.availability import ReservationService
from apps.inventory.services.audit.inventory_audit import InventoryAudit

__all__ = ["StockReservationViewSet"]


class StockReservationViewSet(InventoryBaseViewSet):
    queryset = StockReservation.objects.all()
    serializer_class = StockReservationSerializer
    filterset_class = StockReservationFilter
    pagination_class = InventoryPageNumberPagination
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.stock_reservation.view"})

    def get_permissions(self):
        if self.action in ("create", "release", "commit", "expire"):
            self.required_inventory_permissions = frozenset({"inventory.stock_reservation.manage"})
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StockReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        reservation = ReservationService.create_reservation(tenant=self.get_tenant_object(), product=data["product"], warehouse=data["warehouse"], quantity=data["quantity"], reference_type=data["reference_type"], reference_id=data["reference_id"], expires_at=data.get("expires_at"), actor=self.get_actor())
        return self.created(StockReservationSerializer(reservation).data)

    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, pk=None, **kwargs):
        reservation = self.get_object()
        result = ReservationService.release_reservation(reservation=reservation, actor=self.get_actor())
        return self.success(StockReservationSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="expire")
    def expire(self, request, pk=None, **kwargs):
        reservation = self.get_object()
        result = ReservationService.expire_reservation(reservation=reservation, actor=self.get_actor())
        return self.success(StockReservationSerializer(result).data)