from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin

from apps.inventory.api.filters import StockMovementReasonFilter
from apps.inventory.api.pagination import InventoryPageNumberPagination
from apps.inventory.api.serializers import StockMovementReasonSerializer, StockMovementReasonWriteSerializer
from apps.inventory.api.views.base import InventoryBaseViewSet
from apps.inventory.models import StockMovementReason
from apps.inventory.services.audit.inventory_audit import InventoryAudit

__all__ = ["StockMovementReasonViewSet"]


class StockMovementReasonViewSet(ListModelMixin, RetrieveModelMixin, InventoryBaseViewSet):
    queryset = StockMovementReason.objects.all()
    serializer_class = StockMovementReasonSerializer
    filterset_class = StockMovementReasonFilter
    pagination_class = InventoryPageNumberPagination
    ordering = ("code", "pk")
    permission_classes = (IsAuthenticated,)
    required_inventory_permissions = frozenset({"inventory.reason.view"})

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "activate", "deactivate"):
            self.required_inventory_permissions = frozenset({"inventory.reason.manage"})
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = StockMovementReasonWriteSerializer(data=request.data, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        reason = StockMovementReason.objects.create(tenant=self.get_tenant_object(), created_by_id=self.get_actor().user_id, **serializer.validated_data)
        InventoryAudit.record_reason(reason=reason, actor=self.get_actor(), tenant=self.get_tenant_object(), event_code="inventory.reason_created")
        return self.created(StockMovementReasonSerializer(reason).data)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        before = StockMovementReasonSerializer(instance).data
        serializer = StockMovementReasonWriteSerializer(instance=instance, data=request.data, partial=True, context={"tenant": self.get_tenant_object()})
        serializer.is_valid(raise_exception=True)
        for key, value in serializer.validated_data.items():
            setattr(instance, key, value)
        instance.updated_by_id = self.get_actor().user_id
        instance.save()
        InventoryAudit.record_reason(reason=instance, actor=self.get_actor(), tenant=self.get_tenant_object(), event_code="inventory.reason_updated", before=before)
        return self.success(StockMovementReasonSerializer(instance).data)

    def partial_update(self, request, *args, **kwargs):
        return self.update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        before = StockMovementReasonSerializer(instance).data
        instance.soft_delete(by=request.user)
        InventoryAudit.record_reason(reason=instance, actor=self.get_actor(), tenant=self.get_tenant_object(), event_code="inventory.reason_deactivated", before=before)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None, **kwargs):
        instance = self.get_object()
        instance.is_active = True
        instance.updated_by_id = self.get_actor().user_id
        instance.save(update_fields=["is_active", "updated_by", "updated_at"])
        return self.success(StockMovementReasonSerializer(instance).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.updated_by_id = self.get_actor().user_id
        instance.save(update_fields=["is_active", "updated_by", "updated_at"])
        return self.success(StockMovementReasonSerializer(instance).data)