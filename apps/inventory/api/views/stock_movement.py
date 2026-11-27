from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockMovementFilter
from apps.inventory.api.pagination import InventoryMovementCursorPagination
from apps.inventory.api.serializers import StockMovementPostSerializer, StockMovementSerializer
from apps.inventory.api.views.base import InventoryReadOnlyViewSet
from apps.inventory.models import StockMovement
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["StockMovementViewSet"]


class StockMovementViewSet(InventoryReadOnlyViewSet):
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    filterset_class = StockMovementFilter
    pagination_class = InventoryMovementCursorPagination
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.stock_movement.view"})
    ordering = ("-occurred_at", "-id")

    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)