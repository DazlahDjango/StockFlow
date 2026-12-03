from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.warehouse.api.filters import CapacityFilter
from apps.warehouse.api.pagination import WarehousePagination
from apps.warehouse.api.permissions import CanManageCapacity, CanViewCapacity
from apps.warehouse.api.permissions.base import WarehouseIsAuthenticated, WarehouseScopedPermission
from apps.warehouse.api.serializers import CapacityAdjustSerializer, CapacityCreateSerializer, CapacityListSerializer, CapacitySerializer, CapacityUpdateLimitSerializer
from apps.warehouse.api.views.mixins import TenantSlugMixin
from apps.warehouse.models import Location
from apps.warehouse.services.capacity import CapacityEnforcementService, CapacityLifecycleService, CapacityQueryService
from apps.warehouse.services.warehouse import WarehouseQueryService


class CapacityViewSet(TenantSlugMixin, ViewSet):
    pagination_class = WarehousePagination
    filter_class = CapacityFilter
    permission_classes = [WarehouseIsAuthenticated]

    def get_permissions(self):
        action_map = {
            "list": [CanViewCapacity],
            "retrieve": [CanViewCapacity],
            "create": [CanManageCapacity],
            "update_limit": [CanManageCapacity],
            "enable": [CanManageCapacity],
            "disable": [CanManageCapacity],
            "destroy": [CanManageCapacity],
            "reserve": [CanManageCapacity],
            "release": [CanManageCapacity],
            "utilization": [CanViewCapacity],
        }
        classes = [WarehouseIsAuthenticated(), WarehouseScopedPermission()] + [cls() for cls in action_map.get(self.action, [CanViewCapacity])]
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
        qs = CapacityQueryService.list_for_warehouse(actor, warehouse=warehouse)
        return self._paginate(request, qs, CapacityListSerializer)

    def retrieve(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        record = CapacityQueryService.get(actor, tenant=request.tenant, capacity_id=pk)
        return Response(CapacitySerializer(record).data)

    def create(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        serializer = CapacityCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        location_id = data.pop("location", None)
        location = None
        if location_id is not None:
            location = Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(pk=location_id).first()
            if location is None:
                from apps.warehouse.exceptions import LocationNotFoundError
                raise LocationNotFoundError(details={"location_id": str(location_id)})
        record = CapacityLifecycleService.create(actor, warehouse=warehouse, location=location, request=request, **data)
        return Response(CapacitySerializer(record).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="update-limit")
    def update_limit(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        record = CapacityQueryService.get(actor, tenant=request.tenant, capacity_id=pk)
        serializer = CapacityUpdateLimitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = CapacityLifecycleService.update_limit(actor, capacity=record, new_capacity=serializer.validated_data["capacity"], request=request)
        return Response(CapacitySerializer(record).data)

    @action(detail=True, methods=["post"], url_path="enable")
    def enable(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        record = CapacityQueryService.get(actor, tenant=request.tenant, capacity_id=pk)
        record = CapacityLifecycleService.set_enabled(actor, capacity=record, enabled=True, request=request)
        return Response(CapacitySerializer(record).data)

    @action(detail=True, methods=["post"], url_path="disable")
    def disable(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        record = CapacityQueryService.get(actor, tenant=request.tenant, capacity_id=pk)
        record = CapacityLifecycleService.set_enabled(actor, capacity=record, enabled=False, request=request)
        return Response(CapacitySerializer(record).data)

    def destroy(self, request, warehouse_id=None, pk=None):
        actor = self.get_actor(request)
        record = CapacityQueryService.get(actor, tenant=request.tenant, capacity_id=pk)
        CapacityLifecycleService.soft_delete(actor, capacity=record, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="reserve")
    def reserve(self, request, warehouse_id=None, pk=None):
        record = CapacityQueryService.get(self.get_actor(request), tenant=request.tenant, capacity_id=pk)
        serializer = CapacityAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        CapacityEnforcementService.reserve(warehouse=record.warehouse, location=record.location, unit=record.unit, custom_unit=record.custom_unit, requested=serializer.validated_data["requested"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, warehouse_id=None, pk=None):
        record = CapacityQueryService.get(self.get_actor(request), tenant=request.tenant, capacity_id=pk)
        serializer = CapacityAdjustSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        CapacityEnforcementService.release(warehouse=record.warehouse, location=record.location, unit=record.unit, custom_unit=record.custom_unit, requested=serializer.validated_data["requested"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["get"], url_path="utilization")
    def utilization(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._resolve_warehouse(request, warehouse_id)
        return Response(CapacityQueryService.utilization(actor, warehouse=warehouse))

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)