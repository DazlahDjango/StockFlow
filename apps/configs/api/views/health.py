from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.configs.api.filters.health import HealthCheckResultFilter, HealthProbeDefinitionFilter
from apps.configs.api.permissions import IsPublicHealthEndpoint
from apps.configs.api.serializers.health import DeepHealthSerializer, HealthCheckResultSerializer, HealthProbeDefinitionCreateSerializer, HealthProbeDefinitionSerializer, HealthSummarySerializer, ReadyHealthSerializer, SystemHealthSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import HealthCheckResult, HealthProbeDefinition
from apps.configs.services import health_service


class HealthLiveView(APIView):
    permission_classes = [IsPublicHealthEndpoint]
    authentication_classes = []

    def get(self, request):
        return Response(health_service.live_health(), status=status.HTTP_200_OK)


class HealthReadyView(APIView):
    permission_classes = [IsPublicHealthEndpoint]
    authentication_classes = []

    def get(self, request):
        result = health_service.ready_health()
        status_code = status.HTTP_200_OK if result.get("status") == "healthy" else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(result, status=status_code)


class HealthDeepView(APIView):
    permission_classes = [IsPublicHealthEndpoint]
    authentication_classes = []

    def get(self, request):
        result = health_service.deep_health()
        status_code = status.HTTP_200_OK if result.get("status") == "healthy" else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(result, status=status_code)


class HealthSystemView(PlatformAPIView):
    def get(self, request):
        result = health_service.system_health()
        return envelope(data=result)


class HealthProbeDefinitionListView(PlatformListAPIView):
    model = HealthProbeDefinition
    filterset_class = HealthProbeDefinitionFilter
    serializer_class = HealthProbeDefinitionSerializer

    def get_queryset(self):
        return HealthProbeDefinition.objects.select_related("module").order_by("module_id", "probe_type", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": HealthProbeDefinitionSerializer(items, many=True).data})


class HealthProbeDefinitionCreateView(PlatformAPIView):
    def post(self, request):
        serializer = HealthProbeDefinitionCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        probe = health_service.register_probe(module_id=data["module_id"], probe_type=data["probe_type"], probe_path=data["probe_path"], interval_seconds=data.get("interval_seconds", 60), timeout_seconds=data.get("timeout_seconds", 30), is_public_safe=data.get("is_public_safe", False), is_enabled=data.get("is_enabled", True))
        return envelope(data=HealthProbeDefinitionSerializer(probe).data, status_code=status.HTTP_201_CREATED)


class HealthProbeDefinitionDeleteView(PlatformAPIView):
    def delete(self, request, module_id: int, probe_type: str):
        deleted = health_service.remove_probe(module_id=module_id, probe_type=probe_type)
        return envelope(data={"deleted": deleted})


class HealthProbeRunView(PlatformAPIView):
    def post(self, request, module_id: int):
        results = health_service.run_module_health(module_id=module_id, checked_by=self.get_actor().actor_id)
        return envelope(data={"results": results})


class HealthModuleView(PlatformAPIView):
    def get(self, request, module_id: int):
        result = health_service.module_health(module_id=module_id)
        return envelope(data=result)


class HealthCheckResultListView(PlatformListAPIView):
    model = HealthCheckResult
    filterset_class = HealthCheckResultFilter
    serializer_class = HealthCheckResultSerializer

    def get_queryset(self):
        return HealthCheckResult.objects.select_related("module").order_by("-checked_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": HealthCheckResultSerializer(items, many=True).data})


class HealthModuleHistoryView(PlatformAPIView):
    def get(self, request, module_id: int):
        since = request.query_params.get("since")
        limit = self.get_int_param("limit", 100, minimum=1, maximum=500) or 100
        result = health_service.health_history(module_id=module_id, since=since, limit=limit)
        return envelope(data={"results": result})


class HealthTransitionsView(PlatformAPIView):
    def get(self, request):
        since = request.query_params.get("since")
        if not since:
            return Response({"error": {"code": "missing_since", "message": "'since' query parameter is required.", "status": 400}}, status=status.HTTP_400_BAD_REQUEST)
        result = health_service.state_transitions(since=since)
        return envelope(data={"results": result})


class HealthPruneView(PlatformAPIView):
    def post(self, request):
        deleted = health_service.prune_history()
        return envelope(data={"deleted": deleted})


class HealthTriggerProbesView(PlatformAPIView):
    def post(self, request):
        result = health_service.trigger_due_probes_job(actor=self.get_actor())
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)