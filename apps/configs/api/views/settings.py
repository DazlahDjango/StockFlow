from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.settings import FeatureFlagFilter, PlatformSettingFilter, SettingDefinitionFilter
from apps.configs.api.serializers.settings import FeatureFlagCheckSerializer, FeatureFlagSerializer, FeatureFlagToggleSerializer, FeatureFlagUpdateSerializer, PlatformSettingSerializer, SettingDefinitionCreateSerializer, SettingDefinitionSerializer, SettingGetSerializer, SettingSetSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.managers.settings import FeatureFlagManager, PlatformSettingManager, SettingDefinitionManager
from apps.configs.models import FeatureFlag, PlatformSetting, SettingDefinition
from apps.configs.services import settings_service


class SettingDefinitionListView(PlatformListAPIView):
    model = SettingDefinition
    filterset_class = SettingDefinitionFilter
    serializer_class = SettingDefinitionSerializer

    def get_queryset(self):
        return SettingDefinition.objects.alive().enabled().not_deprecated().ordered_for_display()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": SettingDefinitionSerializer(items, many=True).data})


class SettingDefinitionCreateView(PlatformAPIView):
    def post(self, request):
        serializer = SettingDefinitionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = settings_service.register_setting(key=data["key"], setting_type=data["setting_type"], scope=data.get("scope", "platform"), actor=self.get_actor(), default_value=data.get("default_value"), module_id=data.get("module_id"), enum_values=data.get("enum_values", []), is_secret=data.get("is_secret", False), requires_restart=data.get("requires_restart", False), editable_by=data.get("editable_by", []), description=data.get("description", ""), validation_schema=data.get("validation_schema", {}))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class SettingGetView(PlatformAPIView):
    def post(self, request):
        serializer = SettingGetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = settings_service.get_setting(key=data["key"], tenant_id=data.get("tenant_id") or None, actor=self.get_actor())
        return envelope(data=result)


class SettingSetView(PlatformAPIView):
    def post(self, request):
        serializer = SettingSetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = settings_service.set_setting(key=data["key"], value=data["value"], actor=self.get_actor(), tenant_id=data.get("tenant_id") or None)
        return envelope(data=result)


class SettingDeleteView(PlatformAPIView):
    def delete(self, request, key: str):
        tenant_id = request.query_params.get("tenant_id") or None
        deleted = settings_service.delete_setting_value(key=key, actor=self.get_actor(), tenant_id=tenant_id)
        return envelope(data={"deleted": deleted})


class SettingEffectiveView(PlatformAPIView):
    def get(self, request):
        tenant_id = request.query_params.get("tenant_id") or None
        return envelope(data=settings_service.effective_settings(tenant_id=tenant_id))


class PlatformSettingListView(PlatformListAPIView):
    model = PlatformSetting
    filterset_class = PlatformSettingFilter
    serializer_class = PlatformSettingSerializer

    def get_queryset(self):
        return PlatformSetting.objects.select_related("definition").order_by("definition_id", "tenant_id", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": PlatformSettingSerializer(items, many=True).data})


class FeatureFlagListView(PlatformListAPIView):
    model = FeatureFlag
    filterset_class = FeatureFlagFilter
    serializer_class = FeatureFlagSerializer

    def get_queryset(self):
        return FeatureFlag.objects.alive().ordered_by_key()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": FeatureFlagSerializer(items, many=True).data})


class FeatureFlagCreateView(PlatformAPIView):
    def post(self, request):
        serializer = FeatureFlagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = settings_service.create_flag(key=data["key"], actor=self.get_actor(), rollout=data.get("rollout", "off"), rollout_percentage=data.get("rollout_percentage", 0), is_enabled=data.get("is_enabled", True), tenant_allowlist=data.get("tenant_allowlist", []), user_allowlist=data.get("user_allowlist", []), expires_at=data.get("expires_at"), description=data.get("description", ""))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class FeatureFlagDetailView(PlatformAPIView):
    def get(self, request, key: str):
        flag = FeatureFlagManager().get_by_key(key)
        if flag is None:
            from apps.configs.exceptions import FeatureFlagNotFoundError

            raise FeatureFlagNotFoundError(f"Feature flag '{key}' does not exist.")
        return envelope(data=FeatureFlagSerializer(flag).data)

    def patch(self, request, key: str):
        serializer = FeatureFlagUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        result = settings_service.update_flag(key=key, actor=self.get_actor(), **serializer.validated_data)
        return envelope(data=result)


class FeatureFlagToggleView(PlatformAPIView):
    def post(self, request, key: str):
        serializer = FeatureFlagToggleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = settings_service.toggle_flag(key=key, actor=self.get_actor(), enabled=serializer.validated_data["enabled"])
        return envelope(data=result)


class FeatureFlagCheckView(PlatformAPIView):
    def post(self, request):
        serializer = FeatureFlagCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        enabled = settings_service.is_feature_enabled(key=data["key"], tenant_id=data.get("tenant_id") or None, user_id=data.get("user_id") or None)
        return envelope(data={"key": data["key"], "enabled": enabled})


class FeatureFlagExpireView(PlatformAPIView):
    def post(self, request):
        expired = settings_service.expire_flags()
        return envelope(data={"expired": expired})