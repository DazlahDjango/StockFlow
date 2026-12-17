from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.inventory.api.filters import StockCountFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.permissions import IdempotencyKeyHeaderMixin, RequiresIdempotencyKey
from apps.inventory.api.serializers import StockCountCreateSerializer, StockCountPostSerializer, StockCountSerializer, StockCountSubmitSerializer, VarianceReportSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockCount
from apps.inventory.services.counts import CountSessionService, VarianceService

__all__ = ["StockCountViewSet"]


class StockCountViewSet(IdempotencyKeyHeaderMixin, InventoryBaseViewSet):
    queryset = StockCount.objects.all()
    serializer_class = StockCountSerializer
    filterset_class = StockCountFilter
    pagination_class = InventoryPageNumberPagination
    ordering = ("-opened_at", "-pk")
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.count.view"})

    def get_permissions(self):
        if self.action == "create":
            self.required_inventory_permissions = frozenset({"inventory.count.create"})
        if self.action == "submit":
            self.required_inventory_permissions = frozenset({"inventory.count.submit"})
        if self.action == "review":
            self.required_inventory_permissions = frozenset({"inventory.count.review"})
        if self.action == "post_count":
            self.required_inventory_permissions = frozenset({"inventory.count.post"})
            return [IsAuthenticated(), RequiresIdempotencyKey()]
        if self.action == "cancel":
            self.required_inventory_permissions = frozenset({"inventory.count.cancel"})
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StockCountCreateSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        count = CountSessionService.open_count(tenant=self.get_tenant_object(), warehouse=data["warehouse"], products=data.get("products"), note=data.get("note", ""), actor=self.get_actor())
        return self.created(StockCountSerializer(count).data)

    @action(detail=True, methods=["post"], url_path="submit")
    def submit(self, request, pk=None, **kwargs):
        count = self.get_object()
        serializer = StockCountSubmitSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        result = CountSessionService.submit_count(count=count, entries=serializer.validated_data["entries"], actor=self.get_actor())
        return self.success(StockCountSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="review")
    def review(self, request, pk=None, **kwargs):
        count = self.get_object()
        result = CountSessionService.review_count(count=count, actor=self.get_actor())
        return self.success(StockCountSerializer(result).data)

    @action(detail=True, methods=["get"], url_path="variance")
    def variance(self, request, pk=None, **kwargs):
        count = self.get_object()
        report = VarianceService.report(count=count)
        return self.success(VarianceReportSerializer(report).data)

    @action(detail=True, methods=["post"], url_path="post")
    def post_count(self, request, pk=None, **kwargs):
        count = self.get_object()
        key = self.get_idempotency_key(request)
        serializer = StockCountPostSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        result = VarianceService.post_variance(count=count, idempotency_key=key, reason=serializer.validated_data.get("reason"), note=serializer.validated_data.get("note", ""), actor=self.get_actor())
        return self.success(StockCountSerializer(result).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None, **kwargs):
        count = self.get_object()
        result = CountSessionService.cancel_count(count=count, actor=self.get_actor())
        return self.success(StockCountSerializer(result).data)