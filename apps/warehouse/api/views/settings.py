from rest_framework.response import Response
from rest_framework.views import APIView

from apps.warehouse.api.permissions import CanManageSettings, CanViewSettings
from apps.warehouse.api.permissions.base import WarehouseIsAuthenticated, WarehouseScopedPermission
from apps.warehouse.api.serializers import SettingsCustomMapSerializer, SettingsSerializer, SettingsSetDefaultLocationSerializer, SettingsUpdateSerializer
from apps.warehouse.api.views.mixins import TenantSlugMixin
from apps.warehouse.services.settings import SettingsLifecycleService, SettingsQueryService, SettingsUpdateService
from apps.warehouse.services.warehouse import WarehouseQueryService


class SettingsView(TenantSlugMixin, APIView):
    permission_classes = [WarehouseIsAuthenticated, WarehouseScopedPermission, CanViewSettings]

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH", "POST"):
            return [WarehouseIsAuthenticated(), WarehouseScopedPermission(), CanManageSettings()]
        return [WarehouseIsAuthenticated(), WarehouseScopedPermission(), CanViewSettings()]

    def _warehouse(self, request, warehouse_id):
        actor = self.get_actor(request)
        return WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=warehouse_id)

    def get(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = self._warehouse(request, warehouse_id)
        settings = SettingsQueryService.get(actor, warehouse=warehouse)
        return Response(SettingsSerializer(settings).data)

    def put(self, request, warehouse_id=None):
        return self._update(request, warehouse_id, partial=False)

    def patch(self, request, warehouse_id=None):
        return self._update(request, warehouse_id, partial=True)

    def _update(self, request, warehouse_id, partial):
        actor = self.get_actor(request)
        warehouse = self._warehouse(request, warehouse_id)
        settings = SettingsQueryService.get(actor, warehouse=warehouse)
        serializer = SettingsUpdateSerializer(data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        location_field_map = {
            "default_receiving_location": None,
            "default_dispatch_location": None,
            "default_returns_location": None,
            "default_quarantine_location": None,
        }
        from apps.warehouse.models import Location
        for field in location_field_map:
            if field in data:
                loc_id = data[field]
                if loc_id is None:
                    location_field_map[field] = None
                else:
                    location = Location.objects.for_tenant(warehouse.tenant).for_warehouse(warehouse).filter(pk=loc_id).first()
                    if location is None:
                        from apps.warehouse.exceptions import LocationNotFoundError
                        raise LocationNotFoundError(details={"location_id": str(loc_id)})
                    location_field_map[field] = location
                data.pop(field)
        for field, location in location_field_map.items():
            if location is not None or field in serializer.validated_data:
                data[field] = location
        settings = SettingsUpdateService.update(actor, settings=settings, data=data, request=request)
        return Response(SettingsSerializer(settings).data)

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)


class SettingsResetView(TenantSlugMixin, APIView):
    permission_classes = [WarehouseIsAuthenticated, WarehouseScopedPermission, CanManageSettings]

    def post(self, request, warehouse_id=None):
        actor = self.get_actor(request)
        warehouse = WarehouseQueryService.get(actor, tenant=request.tenant, warehouse_id=warehouse_id)
        settings = SettingsQueryService.get(actor, warehouse=warehouse)
        settings = SettingsLifecycleService.reset_to_defaults(actor, settings=settings, request=request)
        return Response(SettingsSerializer(settings).data)

    def get_actor(self, request):
        from apps.warehouse.access.actor import require_warehouse_actor
        return require_warehouse_actor(request)