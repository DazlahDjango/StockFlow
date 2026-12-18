from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.maintenance import MaintenanceOperationFilter, MaintenanceWindowFilter, PlatformLockFilter
from apps.configs.api.serializers.maintenance import LockAcquireSerializer, LockExtendSerializer, MaintenanceOperationSerializer, MaintenanceWindowCancelSerializer, MaintenanceWindowCreateSerializer, MaintenanceWindowSerializer, PlatformLockSerializer, SystemMaintenanceEnterSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import MaintenanceOperation, MaintenanceWindow, PlatformLock
from apps.configs.services import maintenance_service


class MaintenanceWindowListView(PlatformListAPIView):
    model = MaintenanceWindow
    filterset_class = MaintenanceWindowFilter
    serializer_class = MaintenanceWindowSerializer

    def get_queryset(self):
        return MaintenanceWindow.objects.select_related("module").order_by("starts_at", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": MaintenanceWindowSerializer(items, many=True).data})


class MaintenanceWindowCreateView(PlatformAPIView):
    def post(self, request):
        serializer = MaintenanceWindowCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = maintenance_service.schedule_window(scope=data["scope"], starts_at=data["starts_at"], ends_at=data["ends_at"], actor=self.get_actor(), module_id=data.get("module_id"), reason=data.get("reason", ""))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class MaintenanceWindowDetailView(PlatformAPIView):
    def get(self, request, window_id: int):
        window = MaintenanceWindow.objects.filter(id=window_id).first()
        if window is None:
            from apps.configs.exceptions import MaintenanceWindowNotFoundError

            raise MaintenanceWindowNotFoundError(f"Maintenance window {window_id} not found.")
        return envelope(data=MaintenanceWindowSerializer(window).data)


class MaintenanceWindowStartView(PlatformAPIView):
    def post(self, request, window_id: int):
        result = maintenance_service.start_window(window_id=window_id, actor=self.get_actor())
        return envelope(data=result)


class MaintenanceWindowCompleteView(PlatformAPIView):
    def post(self, request, window_id: int):
        result = maintenance_service.complete_window(window_id=window_id, actor=self.get_actor())
        return envelope(data=result)


class MaintenanceWindowCancelView(PlatformAPIView):
    def post(self, request, window_id: int):
        serializer = MaintenanceWindowCancelSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = maintenance_service.cancel_window(window_id=window_id, reason=serializer.validated_data.get("reason", ""), actor=self.get_actor())
        return envelope(data=result)


class MaintenanceCurrentWindowsView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"windows": maintenance_service.current_windows()})


class MaintenanceUpcomingWindowsView(PlatformAPIView):
    def get(self, request):
        limit = self.get_int_param("limit", 20, minimum=1, maximum=100) or 20
        return envelope(data={"windows": maintenance_service.upcoming_windows(limit=limit)})


class SystemMaintenanceEnterView(PlatformAPIView):
    def post(self, request):
        serializer = SystemMaintenanceEnterSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = maintenance_service.enter_system_maintenance(actor=self.get_actor(), duration_minutes=data.get("duration_minutes", 60), reason=data.get("reason", ""))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class SystemMaintenanceExitView(PlatformAPIView):
    def post(self, request):
        result = maintenance_service.exit_system_maintenance(actor=self.get_actor())
        return envelope(data=result if result else {"active": False})


class MaintenanceOperationListView(PlatformListAPIView):
    model = MaintenanceOperation
    filterset_class = MaintenanceOperationFilter
    serializer_class = MaintenanceOperationSerializer

    def get_queryset(self):
        return MaintenanceOperation.objects.select_related("module", "window").order_by("priority_rank", "scheduled_at", "created_at", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": MaintenanceOperationSerializer(items, many=True).data})


class PlatformLockListView(PlatformListAPIView):
    model = PlatformLock
    filterset_class = PlatformLockFilter
    serializer_class = PlatformLockSerializer

    def get_queryset(self):
        return PlatformLock.objects.select_related("module").order_by("-created_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": PlatformLockSerializer(items, many=True).data})


class PlatformLockAcquireView(PlatformAPIView):
    def post(self, request):
        serializer = LockAcquireSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = maintenance_service.acquire_lock(name=data["name"], scope=data["scope"], holder=data["holder"], ttl_seconds=data.get("ttl_seconds", 7200), module_id=data.get("module_id"))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class PlatformLockReleaseView(PlatformAPIView):
    def post(self, request, lock_id: int):
        maintenance_service.release_lock(lock_id=lock_id)
        return envelope(data={"released": True})


class PlatformLockExtendView(PlatformAPIView):
    def post(self, request, lock_id: int):
        serializer = LockExtendSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = maintenance_service.extend_lock(lock_id=lock_id, ttl_seconds=serializer.validated_data["ttl_seconds"])
        return envelope(data=result)


class PlatformLockStatusView(PlatformAPIView):
    def get(self, request, name: str):
        return envelope(data={"name": name, "held": maintenance_service.is_lock_held(name=name), "holder": maintenance_service.current_holder(name=name)})


class PlatformLockSweepView(PlatformAPIView):
    def post(self, request):
        released = maintenance_service.sweep_expired_locks()
        return envelope(data={"released": released})