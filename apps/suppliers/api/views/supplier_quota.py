# apps/suppliers/api/views/supplier_quota.py

from rest_framework.decorators import action

from apps.suppliers.api.permissions import CanManageSupplierQuotas, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierQuotaDetailSerializer,
    SupplierQuotaUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.models import SupplierQuota
from apps.suppliers.services.quota import (
    decrement_usage,
    ensure_default_quotas,
    get_all_quotas,
    get_quota,
    get_quota_snapshot,
    has_capacity,
    increment_usage,
    reset_usage,
    set_quota_limit,
    set_quota_usage,
)

__all__ = ["SupplierQuotaViewSet"]


class SupplierQuotaViewSet(SupplierBaseViewSet):
    queryset = SupplierQuota.objects.none()
    permission_classes = (IsSupplierTenantMember, CanManageSupplierQuotas)
    lookup_url_kwarg = "key"

    serializer_class_map = {
        "list": SupplierQuotaDetailSerializer,
        "set_limit": SupplierQuotaUpdateSerializer,
        "set_usage": SupplierQuotaUpdateSerializer,
        "increment": SupplierQuotaDetailSerializer,
        "decrement": SupplierQuotaDetailSerializer,
        "reset": SupplierQuotaDetailSerializer,
        "snapshot": SupplierQuotaDetailSerializer,
        "ensure_defaults": SupplierQuotaDetailSerializer,
    }

    def list(self, request):
        quotas = self.service_call(get_all_quotas)
        return self.success(SupplierQuotaDetailSerializer(quotas, many=True, context=self.get_serializer_context()).data)

    def retrieve(self, request, key=None):
        payload = self.service_call(get_quota, key=key)
        return self.success(payload)

    @action(detail=True, methods=["post"], url_path="limit")
    def set_limit(self, request, key=None):
        serializer = SupplierQuotaUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quota = self.service_call(set_quota_limit, key=key, limit=serializer.validated_data.get("limit"))
        return self.success(SupplierQuotaDetailSerializer(quota, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="usage")
    def set_usage(self, request, key=None):
        serializer = SupplierQuotaUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        quota = self.service_call(set_quota_usage, key=key, used=serializer.validated_data.get("used", 0))
        return self.success(SupplierQuotaDetailSerializer(quota, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="increment")
    def increment(self, request, key=None):
        amount = int(request.query_params.get("amount", 1) or 1)
        quota = self.service_call(increment_usage, key=key, amount=amount)
        return self.success(SupplierQuotaDetailSerializer(quota, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="decrement")
    def decrement(self, request, key=None):
        amount = int(request.query_params.get("amount", 1) or 1)
        quota = self.service_call(decrement_usage, key=key, amount=amount)
        return self.success(SupplierQuotaDetailSerializer(quota, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="reset")
    def reset(self, request, key=None):
        quota = self.service_call(reset_usage, key=key)
        return self.success(SupplierQuotaDetailSerializer(quota, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["get"], url_path="has-capacity")
    def has_capacity(self, request, key=None):
        increment = int(request.query_params.get("increment", 1) or 1)
        allowed = self.service_call(has_capacity, key=key, increment=increment)
        return self.success({"key": key, "increment": increment, "has_capacity": allowed})

    @action(detail=False, methods=["get"], url_path="snapshot")
    def snapshot(self, request):
        payload = self.service_call(get_quota_snapshot)
        return self.success(payload)

    @action(detail=False, methods=["post"], url_path="ensure-defaults")
    def ensure_defaults(self, request):
        created = self.service_call(ensure_default_quotas)
        return self.success(SupplierQuotaDetailSerializer(created, many=True, context=self.get_serializer_context()).data)