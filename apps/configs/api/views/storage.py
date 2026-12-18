from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.storage import StorageBackendFilter, StorageBackendHealthFilter
from apps.configs.api.serializers.storage import StorageBackendCreateSerializer, StorageBackendHealthSerializer, StorageBackendSerializer, StorageBackendUpdateSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import StorageBackendNotFoundError
from apps.configs.managers.storage import StorageBackendManager
from apps.configs.models import StorageBackend, StorageBackendHealth
from apps.configs.services.storage import build_adapter_for_backend, supported_backend_types


class StorageBackendListView(PlatformListAPIView):
    model = StorageBackend
    filterset_class = StorageBackendFilter
    serializer_class = StorageBackendSerializer

    def get_queryset(self):
        return StorageBackend.objects.alive().ordered_by_priority()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": StorageBackendSerializer(items, many=True).data})


class StorageBackendCreateView(PlatformAPIView):
    def post(self, request):
        serializer = StorageBackendCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        manager = StorageBackendManager()
        backend = manager.create(name=data["name"], backend_type=data["backend_type"], uri=data["uri"], bucket=data.get("bucket", ""), region=data.get("region", ""), endpoint_url=data.get("endpoint_url", ""), is_enabled=data.get("is_enabled", True), is_primary=data.get("is_primary", False), priority=data.get("priority", 100), metadata=data.get("metadata", {}))
        return envelope(data=StorageBackendSerializer(backend).data, status_code=status.HTTP_201_CREATED)


class StorageBackendDetailView(PlatformAPIView):
    def get(self, request, backend_id: int):
        backend = StorageBackendManager().filter(id=backend_id).first()
        if backend is None:
            raise StorageBackendNotFoundError(f"Storage backend {backend_id} not found.")
        return envelope(data=StorageBackendSerializer(backend).data)

    def patch(self, request, backend_id: int):
        serializer = StorageBackendUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        manager = StorageBackendManager()
        backend = manager.filter(id=backend_id).first()
        if backend is None:
            raise StorageBackendNotFoundError(f"Storage backend {backend_id} not found.")
        payload = dict(serializer.validated_data)
        if payload:
            manager.filter(id=backend_id).update(**payload)
        return envelope(data=StorageBackendSerializer(manager.filter(id=backend_id).first()).data)

    def delete(self, request, backend_id: int):
        manager = StorageBackendManager()
        backend = manager.filter(id=backend_id).first()
        if backend is None:
            raise StorageBackendNotFoundError(f"Storage backend {backend_id} not found.")
        manager.filter(id=backend_id).update(is_deleted=True, deleted_at=__import__("django.utils.timezone", fromlist=["now"]).now(), is_enabled=False)
        return envelope(data={"deleted": True})


class StorageBackendTestView(PlatformAPIView):
    def post(self, request, backend_id: int):
        backend = StorageBackendManager().filter(id=backend_id).first()
        if backend is None:
            raise StorageBackendNotFoundError(f"Storage backend {backend_id} not found.")
        adapter = build_adapter_for_backend(backend)
        result = adapter.health_check()
        StorageBackendManager().filter(id=backend_id).update(is_healthy=result.healthy, last_checked_at=__import__("django.utils.timezone", fromlist=["now"]).now(), last_error=result.message)
        return envelope(data={"healthy": result.healthy, "message": result.message, "latency_ms": result.latency_ms})


class StorageBackendSetPrimaryView(PlatformAPIView):
    def post(self, request, backend_id: int):
        manager = StorageBackendManager()
        backend = manager.filter(id=backend_id).first()
        if backend is None:
            raise StorageBackendNotFoundError(f"Storage backend {backend_id} not found.")
        manager.set_primary(backend_id)
        return envelope(data={"backend_id": backend_id, "is_primary": True})


class StorageBackendSupportedTypesView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"types": supported_backend_types()})


class StorageBackendHealthListView(PlatformListAPIView):
    model = StorageBackendHealth
    filterset_class = StorageBackendHealthFilter
    serializer_class = StorageBackendHealthSerializer

    def get_queryset(self):
        return StorageBackendHealth.objects.select_related("storage_backend").order_by("-checked_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": StorageBackendHealthSerializer(items, many=True).data})


class StorageBackendHealthLatestView(PlatformAPIView):
    def get(self, request):
        items = StorageBackendHealth.objects.latest_per_backend()
        return envelope(data={"results": StorageBackendHealthSerializer(items, many=True).data})