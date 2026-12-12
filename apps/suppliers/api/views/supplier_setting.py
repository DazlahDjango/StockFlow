# apps/suppliers/api/views/supplier_setting.py

from rest_framework.decorators import action

from apps.suppliers.api.permissions import CanManageSupplierSettings, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierSettingBulkUpdateSerializer,
    SupplierSettingDetailSerializer,
    SupplierSettingUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.models import SupplierSetting
from apps.suppliers.services.setting import (
    ensure_default_settings,
    get_all_settings,
    get_setting,
    reset_setting,
    reset_settings,
    set_setting,
    set_settings,
)

__all__ = ["SupplierSettingViewSet"]


class SupplierSettingViewSet(SupplierBaseViewSet):
    queryset = SupplierSetting.objects.none()
    permission_classes = (IsSupplierTenantMember, CanManageSupplierSettings)
    lookup_url_kwarg = "key"

    serializer_class_map = {
        "list": SupplierSettingDetailSerializer,
        "set_value": SupplierSettingUpdateSerializer,
        "bulk_set": SupplierSettingBulkUpdateSerializer,
        "reset_value": SupplierSettingDetailSerializer,
        "ensure_defaults": SupplierSettingDetailSerializer,
    }

    def list(self, request):
        settings = self.service_call(get_all_settings)
        return self.success(SupplierSettingDetailSerializer(settings, many=True, context=self.get_serializer_context()).data)

    def retrieve(self, request, key=None):
        payload = self.service_call(get_setting, key=key)
        return self.success(payload)

    @action(detail=True, methods=["post"], url_path="set")
    def set_value(self, request, key=None):
        serializer = SupplierSettingUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        setting = self.service_call(
            set_setting,
            key=key,
            value=serializer.validated_data["value"],
            is_enabled=serializer.validated_data.get("is_enabled", True),
        )
        return self.success(SupplierSettingDetailSerializer(setting, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="reset")
    def reset_value(self, request, key=None):
        setting = self.service_call(reset_setting, key=key)
        return self.success(SupplierSettingDetailSerializer(setting, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["post"], url_path="bulk-set")
    def bulk_set(self, request):
        serializer = SupplierSettingBulkUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        results = self.service_call(set_settings, entries=serializer.validated_data["entries"])
        return self.success(SupplierSettingDetailSerializer(results, many=True, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["post"], url_path="reset-all")
    def reset_all(self, request):
        results = self.service_call(reset_settings)
        return self.success(SupplierSettingDetailSerializer(results, many=True, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["post"], url_path="ensure-defaults")
    def ensure_defaults(self, request):
        created = self.service_call(ensure_default_settings)
        return self.success(SupplierSettingDetailSerializer(created, many=True, context=self.get_serializer_context()).data)