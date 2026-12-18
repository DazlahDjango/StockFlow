from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.serializers.registry import ModuleDependencySerializer, ModuleMaintenanceExitSerializer, ModuleStateActionSerializer, ModuleSyncSerializer, RegisteredModuleCreateSerializer, RegisteredModuleSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import ModuleDependency, RegisteredModule
from apps.configs.querysets.registry import ModuleDependencyQuerySet, RegisteredModuleQuerySet
from apps.configs.services import registry_service


class RegisteredModuleListView(PlatformListAPIView):
    model = RegisteredModule
    filterset_class = __import__("apps.configs.api.filters.registry", fromlist=["RegisteredModuleFilter"]).RegisteredModuleFilter
    serializer_class = RegisteredModuleSerializer

    def get_queryset(self):
        return RegisteredModule.objects.ordered_for_display()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RegisteredModuleSerializer(items, many=True).data})


class RegisteredModuleCreateView(PlatformAPIView):
    def post(self, request):
        serializer = RegisteredModuleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = registry_service.register(actor=self.get_actor(), app_label=data["app_label"], verbose_name=data.get("verbose_name", ""), version=data.get("version", ""), category=data.get("category"), owner=data.get("owner", ""), health_probe=data.get("health_probe", ""), url_prefix=data.get("url_prefix", ""), api_version=data.get("api_version", ""), dependencies=data.get("dependencies", []), metadata=data.get("metadata", {}), is_core=data.get("is_core", False), is_enabled=data.get("is_enabled"))
        return envelope(data=result, status_code=status.HTTP_201_CREATED if result.get("created") else status.HTTP_200_OK)


class RegisteredModuleDetailView(PlatformAPIView):
    def get(self, request, app_label: str):
        data = registry_service.get_module(app_label=app_label)
        return envelope(data=data)

    def delete(self, request, app_label: str):
        result = registry_service.unregister(app_label=app_label, actor=self.get_actor())
        return envelope(data=result)


class RegisteredModuleSyncView(PlatformAPIView):
    def post(self, request):
        serializer = ModuleSyncSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = registry_service.sync(installed_apps=serializer.validated_data["installed_apps"], actor=self.get_actor(), registry_snapshot=serializer.validated_data.get("registry_snapshot"))
        return envelope(data=result)


class RegisteredModuleEnableView(PlatformAPIView):
    def post(self, request, app_label: str):
        result = registry_service.enable(app_label=app_label, actor=self.get_actor())
        return envelope(data=result)


class RegisteredModuleDisableView(PlatformAPIView):
    def post(self, request, app_label: str):
        serializer = ModuleStateActionSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = registry_service.disable(app_label=app_label, actor=self.get_actor())
        return envelope(data=result)


class RegisteredModuleEnterMaintenanceView(PlatformAPIView):
    def post(self, request, app_label: str):
        result = registry_service.enter_maintenance(app_label=app_label, actor=self.get_actor())
        return envelope(data=result)


class RegisteredModuleExitMaintenanceView(PlatformAPIView):
    def post(self, request, app_label: str):
        serializer = ModuleMaintenanceExitSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = registry_service.exit_maintenance(app_label=app_label, actor=self.get_actor(), target_status=serializer.validated_data.get("target_status", "enabled"))
        return envelope(data=result)


class RegisteredModuleValidateView(PlatformAPIView):
    def get(self, request):
        result = registry_service.validate(actor=self.get_actor())
        return envelope(data=result)


class RegisteredModuleDependencyMapView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"dependency_map": registry_service.dependency_map(), "reverse_dependency_map": registry_service.reverse_dependency_map()})


class RegisteredModuleDependentsView(PlatformAPIView):
    def get(self, request, app_label: str):
        return envelope(data={"app_label": app_label, "dependents": registry_service.dependents_of(app_label=app_label)})


class ModuleDependencyListView(PlatformListAPIView):
    model = ModuleDependency
    filterset_class = __import__("apps.configs.api.filters.registry", fromlist=["ModuleDependencyFilter"]).ModuleDependencyFilter
    serializer_class = ModuleDependencySerializer

    def get_queryset(self):
        return ModuleDependency.objects.select_related("module", "dependency").order_by("module_id", "dependency_id", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": ModuleDependencySerializer(items, many=True).data})