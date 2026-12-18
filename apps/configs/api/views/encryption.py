from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.encryption import EncryptionKeyFilter, KeyProviderConfigFilter, KeyRotationFilter, KeyVersionFilter
from apps.configs.api.serializers.encryption import EncryptionKeyCreateSerializer, EncryptionKeySerializer, KeyCompromiseSerializer, KeyProviderConfigCreateSerializer, KeyProviderConfigSerializer, KeyRotationSerializer, KeyRotationTriggerSerializer, KeyVersionSerializer, UnwrapSecretSerializer, WrapSecretSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import KeyNotFoundError, KeyProviderNotFoundError
from apps.configs.managers.encryption import EncryptionKeyManager, KeyProviderConfigManager, KeyRotationManager, KeyVersionManager
from apps.configs.models import EncryptionKey, KeyProviderConfig, KeyRotation, KeyVersion
from apps.configs.services import encryption_service
from apps.configs.services.key_provider import build_provider_for_config, supported_provider_types


class KeyProviderConfigListView(PlatformListAPIView):
    model = KeyProviderConfig
    filterset_class = KeyProviderConfigFilter
    serializer_class = KeyProviderConfigSerializer

    def get_queryset(self):
        return KeyProviderConfig.objects.ordered_by_priority()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": KeyProviderConfigSerializer(items, many=True).data})


class KeyProviderConfigCreateView(PlatformAPIView):
    def post(self, request):
        serializer = KeyProviderConfigCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        provider_config = KeyProviderConfigManager().create(name=data["name"], provider_type=data["provider_type"], is_enabled=data.get("is_enabled", True), is_primary=data.get("is_primary", False), priority=data.get("priority", 100), tenant_id=data.get("tenant_id", ""), supported_purposes=data.get("supported_purposes", []), metadata=data.get("metadata", {}))
        return envelope(data=KeyProviderConfigSerializer(provider_config).data, status_code=status.HTTP_201_CREATED)


class KeyProviderConfigDetailView(PlatformAPIView):
    def get(self, request, config_id: int):
        config = KeyProviderConfigManager().filter(id=config_id).first()
        if config is None:
            raise KeyProviderNotFoundError(f"Key provider config {config_id} not found.")
        return envelope(data=KeyProviderConfigSerializer(config).data)

    def delete(self, request, config_id: int):
        manager = KeyProviderConfigManager()
        config = manager.filter(id=config_id).first()
        if config is None:
            raise KeyProviderNotFoundError(f"Key provider config {config_id} not found.")
        manager.filter(id=config_id).update(is_enabled=False)
        return envelope(data={"disabled": True})


class KeyProviderConfigHealthView(PlatformAPIView):
    def post(self, request, config_id: int):
        config = KeyProviderConfigManager().filter(id=config_id).first()
        if config is None:
            raise KeyProviderNotFoundError(f"Key provider config {config_id} not found.")
        provider = build_provider_for_config(config)
        result = provider.health_check()
        KeyProviderConfigManager().filter(id=config_id).update(is_healthy=result.healthy, last_checked_at=__import__("django.utils.timezone", fromlist=["now"]).now(), last_error=result.message)
        return envelope(data={"healthy": result.healthy, "message": result.message, "latency_ms": result.latency_ms})


class KeyProviderSupportedTypesView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"types": supported_provider_types()})


class EncryptionKeyListView(PlatformListAPIView):
    model = EncryptionKey
    filterset_class = EncryptionKeyFilter
    serializer_class = EncryptionKeySerializer

    def get_queryset(self):
        return EncryptionKey.objects.select_related("provider_config").ordered_by_purpose()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": EncryptionKeySerializer(items, many=True).data})


class EncryptionKeyCreateView(PlatformAPIView):
    def post(self, request):
        serializer = EncryptionKeyCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = encryption_service.create_key(name=data["name"], purpose=data["purpose"], actor=self.get_actor(), algorithm=data.get("algorithm", "aes_256_gcm"), provider_config_id=data.get("provider_config_id"), tenant_id=data.get("tenant_id", ""), expires_at=data.get("expires_at"), next_rotation_at=data.get("next_rotation_at"))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class EncryptionKeyDetailView(PlatformAPIView):
    def get(self, request, key_id: int):
        key = EncryptionKeyManager().filter(id=key_id).first()
        if key is None:
            raise KeyNotFoundError(f"Key {key_id} not found.")
        return envelope(data=EncryptionKeySerializer(key).data)


class EncryptionKeyRotateView(PlatformAPIView):
    def post(self, request, key_id: int):
        serializer = KeyRotationTriggerSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = encryption_service.rotate_key(key_id=key_id, actor=self.get_actor(), trigger=serializer.validated_data.get("trigger", "manual"))
        return envelope(data=result)


class EncryptionKeyCompromiseView(PlatformAPIView):
    def post(self, request, key_id: int):
        serializer = KeyCompromiseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = encryption_service.compromise_key(key_id=key_id, reason=serializer.validated_data["reason"], actor=self.get_actor())
        return envelope(data=result)


class EncryptionKeyRetireView(PlatformAPIView):
    def post(self, request, key_id: int):
        result = encryption_service.retire_key(key_id=key_id, actor=self.get_actor())
        return envelope(data=result)


class EncryptionKeyDestroyView(PlatformAPIView):
    def post(self, request, key_id: int):
        result = encryption_service.destroy_key(key_id=key_id, actor=self.get_actor())
        return envelope(data=result)


class EncryptionKeyVersionsView(PlatformAPIView):
    def get(self, request, key_id: int):
        return envelope(data={"versions": encryption_service.key_versions(key_id=key_id)})


class EncryptionKeyRotationHistoryView(PlatformAPIView):
    def get(self, request, key_id: int):
        return envelope(data={"history": encryption_service.key_rotation_history(key_id=key_id)})


class EncryptionKeyHealthView(PlatformAPIView):
    def get(self, request):
        return envelope(data=encryption_service.key_health())


class EncryptionKeyRotateDueView(PlatformAPIView):
    def post(self, request):
        results = encryption_service.rotate_due_keys(actor=self.get_actor())
        return envelope(data={"processed": len(results), "results": results})


class EncryptionKeyExpiredView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"keys": encryption_service.expired_keys()})


class EncryptionKeyDueRotationView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"keys": encryption_service.due_rotation_keys()})


class WrapSecretView(PlatformAPIView):
    def post(self, request):
        serializer = WrapSecretSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = encryption_service.wrap_secret(plaintext=data["plaintext"], purpose=data["purpose"], tenant_id=data.get("tenant_id", ""), actor=self.get_actor())
        return envelope(data=result)


class UnwrapSecretView(PlatformAPIView):
    def post(self, request):
        serializer = UnwrapSecretSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = encryption_service.unwrap_secret(blob=serializer.validated_data["blob"], actor=self.get_actor())
        import base64

        return envelope(data={"plaintext": base64.b64encode(result).decode("utf-8")})


class KeyVersionListView(PlatformListAPIView):
    model = KeyVersion
    filterset_class = KeyVersionFilter
    serializer_class = KeyVersionSerializer

    def get_queryset(self):
        return KeyVersion.objects.select_related("encryption_key").order_by("encryption_key_id", "-version_number", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": KeyVersionSerializer(items, many=True).data})


class KeyRotationListView(PlatformListAPIView):
    model = KeyRotation
    filterset_class = KeyRotationFilter
    serializer_class = KeyRotationSerializer

    def get_queryset(self):
        return KeyRotation.objects.select_related("encryption_key").order_by("-created_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": KeyRotationSerializer(items, many=True).data})