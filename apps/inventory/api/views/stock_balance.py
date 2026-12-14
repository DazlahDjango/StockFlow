from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockBalanceFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.serializers import AvailabilityResponseSerializer, StockBalanceSerializer
from apps.inventory.api.views.base import InventoryReadOnlyViewSet
from apps.inventory.models import StockBalance
from apps.inventory.services.availability import AvailabilityService

__all__ = ["StockBalanceViewSet"]


class StockBalanceViewSet(InventoryReadOnlyViewSet):
    queryset = StockBalance.objects.all()
    serializer_class = StockBalanceSerializer
    filterset_class = StockBalanceFilter
    pagination_class = InventoryPageNumberPagination
    ordering = ("product_id", "warehouse_id", "pk")
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.stock_balance.view"})

    @action(detail=False, methods=["get"], url_path="availability")
    def availability(self, request, *args, **kwargs):
        product = request.query_params.get("product")
        warehouse = request.query_params.get("warehouse")
        if product is None:
            return self.success(data={"error": "product is required"}, status_code=400)
        snapshot = AvailabilityService.snapshot(tenant=self.get_tenant_object(), product=product, warehouse=warehouse)
        data = AvailabilityResponseSerializer(snapshot).data if not isinstance(snapshot, dict) else snapshot
        return self.success({"product_id": snapshot.product_id, "warehouse_id": snapshot.warehouse_id, "on_hand": str(snapshot.on_hand), "reserved": str(snapshot.reserved), "available": str(snapshot.available), "incoming": str(snapshot.incoming)})