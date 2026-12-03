from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.warehouse.api.filters import WarehouseFilter
from apps.warehouse.api.pagination import WarehousePagination
from apps.warehouse.api.permissions import CanActivateWarehouse, CanArchiveWarehouse, CanCreateWarehouse, CanDeleteWarehouse, CanSetDefaultWarehouse, CanSuspendWarehouse, CanUpdateWarehouse, CanViewWarehouse
from apps.warehouse.api.permissions.base import WarehouseIsAuthenticated
from apps.warehouse.api.serializers import WarehouseCreateSerializer, WarehouseLifecycleActionSerializer, WarehouseListSerializer, WarehouseSerializer, WarehouseSetDefaultSerializer, WarehouseUpdateSerializer
from apps.warehouse.api.views.mixins import TenantSlugMixin
from apps.warehouse.services.warehouse import WarehouseLifecycleService, WarehouseQueryService, WarehouseUpdateService


class WarehouseViewSet(TenantSlugMixin, ViewSet):
    pagination_class = WarehousePagination
    filter_class = WarehouseFilter
    permission_classes = [WarehouseIsAuthenticated]

    def get_permissions(self):
        action_map = {
            "list": [CanViewWarehouse],
            "retrieve": [CanViewWarehouse],
            "create": [CanCreateWarehouse],
            "update": [CanUpdateWarehouse],
            "partial_update": [CanUpdateWarehouse],
            "activate": [CanActivateWarehouse],
            "deactivate": [CanUpdateWarehouse],
            "suspend": [CanSuspendWarehouse],
            "resume": [CanActivateWarehouse],
            "archive": [CanArchiveWarehouse],
            "restore": [CanArchiveWarehouse],
            "destroy": [CanDeleteWarehouse],
            "set_default": [CanSetDefaultWarehouse],
            "unset_default": [CanSetDefaultWarehouse],
        }
        classes = [WarehouseIsAuthenticated()] + [cls() for cls in action_map.get(self.action, [CanViewWarehouse])]
        return classes

    def _paginate(self, request, queryset, serializer_class):
        filter_backend = self.filter_class(data=request.query_params, queryset=queryset)
        queryset = filter_backend.qs
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = serializer_class(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def list(self, request):
        actor = self.get_actor(request)
        qs = WarehouseQueryService.list(actor, tenant=request.tenant, search=request.query_params.get("search"))
        return self._paginate(request, qs.with_counts() if hasattr(qs, "with_counts") else qs, WarehouseListSerializer)

    def retrieve(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        return Response(WarehouseSerializer(warehouse).data)

    def create(self, request):
        actor = self.get_actor(request)
        serializer = WarehouseCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        warehouse = WarehouseLifecycleService.create(actor, tenant=request.tenant, request=request, **serializer.validated_data)
        return Response(WarehouseSerializer(warehouse).data, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        return self._update(request, pk, partial=False)

    def partial_update(self, request, pk=None):
        return self._update(request, pk, partial=True)

    def _update(self, request, pk, partial):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        serializer = WarehouseUpdateSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        warehouse = WarehouseUpdateService.update_details(actor, warehouse=warehouse, data=serializer.validated_data, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    def destroy(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        serializer = WarehouseLifecycleActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        WarehouseLifecycleService.soft_delete(actor, warehouse=warehouse, reason=serializer.validated_data.get("reason", ""), request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.activate(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.deactivate(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="suspend")
    def suspend(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.suspend(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="resume")
    def resume(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.resume(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        serializer = WarehouseLifecycleActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        warehouse = WarehouseLifecycleService.archive(actor, warehouse=warehouse, reason=serializer.validated_data.get("reason", ""), request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk, include_deleted=True)
        warehouse = WarehouseLifecycleService.restore(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.set_default(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    @action(detail=True, methods=["post"], url_path="unset-default")
    def unset_default(self, request, pk=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=pk)
        warehouse = WarehouseLifecycleService.unset_default(actor, warehouse=warehouse, request=request)
        return Response(WarehouseSerializer(warehouse).data)

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)