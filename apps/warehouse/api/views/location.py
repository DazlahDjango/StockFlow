from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.warehouse.api.filters import LocationFilter
from apps.warehouse.api.pagination import WarehousePagination
from apps.warehouse.api.permissions import CanArchiveLocation, CanCreateLocation, CanDeleteLocation, CanMoveLocation, CanSetDefaultLocation, CanUpdateLocation, CanViewLocation
from apps.warehouse.api.permissions.base import WarehouseIsAuthenticated, WarehouseScopedPermission
from apps.warehouse.api.serializers import LocationCreateSerializer, LocationListSerializer, LocationMoveSerializer, LocationSerializer, LocationSetDefaultSerializer, LocationTreeSerializer, LocationUpdateSerializer
from apps.warehouse.api.views.mixins import TenantSlugMixin
from apps.warehouse.exceptions import LocationNotFoundError
from apps.warehouse.constants import LocationStatus
from apps.warehouse.models import Location
from apps.warehouse.services.location import LocationLifecycleService, LocationQueryService, LocationUpdateService
from apps.warehouse.services.warehouse import WarehouseQueryService


class LocationViewSet(TenantSlugMixin, ViewSet):
    pagination_class = WarehousePagination
    filter_class = LocationFilter
    permission_classes = [WarehouseIsAuthenticated]

    def get_permissions(self):
        action_map = {
            "list": [CanViewLocation],
            "retrieve": [CanViewLocation],
            "create": [CanCreateLocation],
            "update": [CanUpdateLocation],
            "partial_update": [CanUpdateLocation],
            "move": [CanMoveLocation],
            "archive": [CanArchiveLocation],
            "restore": [CanArchiveLocation],
            "destroy": [CanDeleteLocation],
            "set_default": [CanSetDefaultLocation],
            "unset_default": [CanSetDefaultLocation],
            "tree": [CanViewLocation],
            "defaults": [CanViewLocation],
        }
        classes = [WarehouseIsAuthenticated(), WarehouseScopedPermission()] + [cls() for cls in action_map.get(self.action, [CanViewLocation])]
        return classes

    def _paginate(self, request, queryset, serializer_class):
        filter_backend = self.filter_class(data=request.query_params, queryset=queryset)
        queryset = filter_backend.qs
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = serializer_class(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def _resolve_warehouse(self, request, warehouse_id):
        actor = self.get_actor(request)
        return WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=warehouse_id)

    def list(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        qs = LocationQueryService.list(actor, warehouse=warehouse)
        return self._paginate(request, qs, LocationListSerializer)

    def retrieve(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        return Response(LocationSerializer(location).data)

    def create(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        serializer = LocationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        parent_id = data.pop("parent", None)
        parent = None
        if parent_id is not None:
            parent = LocationQueryService.get(actor, warehouse=warehouse, location_id=parent_id)
        location = LocationLifecycleService.create(actor, warehouse=warehouse, parent=parent, request=request, **data)
        return Response(LocationSerializer(location).data, status=status.HTTP_201_CREATED)

    def update(self, request, warehouse_id=None, pk=None):
        return self._update(request, warehouse_id, pk, partial=False)

    def partial_update(self, request, warehouse_id=None, pk=None):
        return self._update(request, warehouse_id, pk, partial=True)

    def _update(self, request, warehouse_id, pk, partial):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        serializer = LocationUpdateSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        new_status = data.pop("status", None)
        if data:
            location = LocationUpdateService.update(actor, location=location, data=data, request=request)
        if new_status is not None and new_status != location.status:
            if new_status == LocationStatus.ARCHIVED:
                location = LocationLifecycleService.archive(actor, location=location, reason="status_transition", request=request)
            else:
                location = LocationUpdateService.change_status(actor, location=location, new_status=new_status, request=request)
        return Response(LocationSerializer(location).data)

    def destroy(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        LocationLifecycleService.soft_delete(actor, location=location, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="move")
    def move(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        serializer = LocationMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        parent_id = serializer.validated_data.get("parent")
        parent = LocationQueryService.get(actor, warehouse=warehouse, location_id=parent_id) if parent_id else None
        location = LocationLifecycleService.move(actor, location=location, new_parent=parent, request=request)
        return Response(LocationSerializer(location).data)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        location = LocationLifecycleService.archive(actor, location=location, request=request)
        return Response(LocationSerializer(location).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk, include_deleted=True)
        location = LocationLifecycleService.restore(actor, location=location, request=request)
        return Response(LocationSerializer(location).data)

    @action(detail=True, methods=["post"], url_path="set-default")
    def set_default(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        location = LocationQueryService.get(actor, warehouse=warehouse, location_id=pk)
        serializer = LocationSetDefaultSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        flag = serializer.validated_data["flag"]
        value = serializer.validated_data["value"]
        location = LocationLifecycleService.set_default(actor, location=location, flag=flag, request=request) if value else LocationLifecycleService.unset_default(actor, location=location, flag=flag, request=request)
        return Response(LocationSerializer(location).data)

    @action(detail=False, methods=["get"], url_path="tree")
    def tree(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        qs = LocationQueryService.tree(actor, warehouse=warehouse)
        return Response(LocationTreeSerializer(qs, many=True).data)

    @action(detail=False, methods=["get"], url_path="defaults")
    def defaults(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        defaults = LocationQueryService.defaults(actor, warehouse=warehouse)
        return Response({role: (LocationSerializer(location).data if location else None) for role, location in defaults.items()})

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)