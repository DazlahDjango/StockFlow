from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockTransferFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.permissions import IdempotencyKeyHeaderMixin, RequiresIdempotencyKey
from apps.inventory.api.serializers import StockTransferCreateSerializer, StockTransferSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockTransfer
from apps.inventory.services.posting.transfer import TransferService

__all__ = ["StockTransferViewSet"]


class StockTransferViewSet(IdempotencyKeyHeaderMixin, InventoryBaseViewSet):
    queryset = StockTransfer.objects.all()
    serializer_class = StockTransferSerializer
    filterset_class = StockTransferFilter
    pagination_class = InventoryPageNumberPagination
    ordering = ("-created_at", "-pk")
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.transfer.view"})

    def get_permissions(self):
        if self.action == "create":
            self.required_inventory_permissions = frozenset({"inventory.transfer.create"})
            return [IsAuthenticated(), RequiresIdempotencyKey()]
        if self.action == "approve":
            self.required_inventory_permissions = frozenset({"inventory.transfer.approve"})
        if self.action == "complete":
            self.required_inventory_permissions = frozenset({"inventory.transfer.complete"})
            return [IsAuthenticated(), RequiresIdempotencyKey()]
        if self.action == "cancel":
            self.required_inventory_permissions = frozenset({"inventory.transfer.cancel"})
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StockTransferCreateSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        transfer = TransferService.create_transfer(tenant=self.get_tenant_object(), source_warehouse=data["source_warehouse"], destination_warehouse=data["destination_warehouse"], lines=data["lines"], note=data.get("note", ""), actor=self.get_actor())
        return self.created(StockTransferSerializer(transfer).data)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None, **kwargs):
        transfer = self.get_object()
        result = TransferService.approve_transfer(transfer=transfer, actor=self.get_actor())
        return self.success(StockTransferSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None, **kwargs):
        transfer = self.get_object()
        key = self.get_idempotency_key(request)
        result = TransferService.complete_transfer(transfer=transfer, idempotency_key=key, actor=self.get_actor())
        return self.success(StockTransferSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None, **kwargs):
        transfer = self.get_object()
        result = TransferService.cancel_transfer(transfer=transfer, actor=self.get_actor())
        return self.success(StockTransferSerializer(result).data)