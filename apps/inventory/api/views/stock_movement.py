from rest_framework import status
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockMovementFilter
from apps.inventory.api.pagination import InventoryMovementCursorPagination
from apps.inventory.api.serializers import StockBalanceSerializer, StockMovementPostSerializer, StockMovementSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockMovement
from apps.inventory.services.posting.ledger import LedgerService, MovementRequest

__all__ = ["StockMovementViewSet"]


class StockMovementViewSet(ListModelMixin, RetrieveModelMixin, InventoryBaseViewSet):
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
        return self.success(self.get_serializer(self.get_object()).data)

    def create(self, request, *args, **kwargs):
        payload = request.data.copy()
        payload.setdefault("idempotency_key", request.headers.get("Idempotency-Key", ""))
        serializer = StockMovementPostSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = LedgerService.post(
            MovementRequest(
                tenant=self.get_tenant_object(),
                product=data["product"],
                warehouse=data["warehouse"],
                movement_type=data["movement_type"],
                quantity=data["quantity"],
                reference_type=data["reference_type"],
                reference_id=data["reference_id"],
                occurred_at=data.get("occurred_at"),
                reason=data.get("reason"),
                note=data.get("note", ""),
                idempotency_key=data["idempotency_key"],
                actor=self.get_actor(),
            )
        )
        return self.created(
            {
                "movement": self.get_serializer(result.movement).data,
                "balance": StockBalanceSerializer(result.balance).data,
                "idempotent_replay": result.idempotent_replay,
            }
        )