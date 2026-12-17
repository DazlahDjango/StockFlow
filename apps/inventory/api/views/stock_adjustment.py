from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockAdjustmentFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.permissions import IdempotencyKeyHeaderMixin, RequiresIdempotencyKey
from apps.inventory.api.serializers import StockAdjustmentCreateSerializer, StockAdjustmentSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockAdjustment
from apps.inventory.services.posting.adjustment import AdjustmentService

__all__ = ["StockAdjustmentViewSet"]


class StockAdjustmentViewSet(IdempotencyKeyHeaderMixin, InventoryBaseViewSet):
    queryset = StockAdjustment.objects.all()
    serializer_class = StockAdjustmentSerializer
    filterset_class = StockAdjustmentFilter
    pagination_class = InventoryPageNumberPagination
    ordering = ("-created_at", "-pk")
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.adjustment.view"})

    def get_permissions(self):
        if self.action == "create":
            self.required_inventory_permissions = frozenset({"inventory.adjustment.create"})
        if self.action == "approve":
            self.required_inventory_permissions = frozenset({"inventory.adjustment.approve"})
        if self.action == "reject":
            self.required_inventory_permissions = frozenset({"inventory.adjustment.reject"})
        if self.action == "post_adjustment":
            self.required_inventory_permissions = frozenset({"inventory.adjustment.post"})
            return [IsAuthenticated(), RequiresIdempotencyKey()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StockAdjustmentCreateSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        adjustment = AdjustmentService.create_adjustment(tenant=self.get_tenant_object(), warehouse=data["warehouse"], reason=data["reason"], lines=data["lines"], note=data.get("note", ""), actor=self.get_actor())
        return self.created(StockAdjustmentSerializer(adjustment).data)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None, **kwargs):
        adjustment = self.get_object()
        result = AdjustmentService.approve_adjustment(adjustment=adjustment, actor=self.get_actor())
        return self.success(StockAdjustmentSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, pk=None, **kwargs):
        adjustment = self.get_object()
        result = AdjustmentService.reject_adjustment(adjustment=adjustment, actor=self.get_actor())
        return self.success(StockAdjustmentSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="post")
    def post_adjustment(self, request, pk=None, **kwargs):
        adjustment = self.get_object()
        key = self.get_idempotency_key(request)
        result = AdjustmentService.post_adjustment(adjustment=adjustment, idempotency_key=key, actor=self.get_actor())
        return self.success(StockAdjustmentSerializer(result).data)