from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.jobs import PlatformJobFilter
from apps.configs.api.serializers.jobs import JobCancelSerializer, JobCreateSerializer, JobHeartbeatSerializer, PlatformJobSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import PlatformJob
from apps.configs.services import job_service


class PlatformJobListView(PlatformListAPIView):
    model = PlatformJob
    filterset_class = PlatformJobFilter
    serializer_class = PlatformJobSerializer

    def get_queryset(self):
        return PlatformJob.objects.ordered_newest()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": PlatformJobSerializer(items, many=True).data})


class PlatformJobCreateView(PlatformAPIView):
    def post(self, request):
        serializer = JobCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        job = job_service.create_job(job_type=data["job_type"], actor=self.get_actor(), priority=data.get("priority", "normal"), queue_name=data.get("queue_name", ""), parameters=data.get("parameters", {}), target_type=data.get("target_type", ""), target_id=data.get("target_id", ""), parent_job_id=data.get("parent_job_id"), module_id=data.get("module_id"), idempotency_key=data.get("idempotency_key", ""), correlation_id=data.get("correlation_id") or self.get_correlation_id(), scheduled_at=data.get("scheduled_at"), timeout_seconds=data.get("timeout_seconds", 3600), metadata=data.get("metadata", {}))
        return envelope(data=PlatformJobSerializer(job).data, status_code=status.HTTP_201_CREATED)


class PlatformJobDetailView(PlatformAPIView):
    def get(self, request, job_id: int):
        job = job_service.get_job(job_id=job_id)
        return envelope(data=PlatformJobSerializer(job).data)


class PlatformJobCancelView(PlatformAPIView):
    def post(self, request, job_id: int):
        serializer = JobCancelSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        job = job_service.cancel_job(job_id=job_id, reason=serializer.validated_data.get("reason", ""), actor=self.get_actor())
        return envelope(data=PlatformJobSerializer(job).data)


class PlatformJobHeartbeatView(PlatformAPIView):
    def post(self, request, job_id: int):
        serializer = JobHeartbeatSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        job = job_service.heartbeat(job_id=job_id, progress_percent=serializer.validated_data.get("progress_percent"))
        return envelope(data=PlatformJobSerializer(job).data)


class PlatformJobSummaryView(PlatformAPIView):
    def get(self, request):
        since = request.query_params.get("since")
        return envelope(data=job_service.job_summary(since=since))


class PlatformJobQueueDepthView(PlatformAPIView):
    def get(self, request):
        return envelope(data={"queue_depth": job_service.queue_depth(), "by_type": job_service.queue_depth_by_type()})


class PlatformJobRequeueView(PlatformAPIView):
    def post(self, request):
        requeued = job_service.requeue_retries()
        return envelope(data={"requeued": requeued})


class PlatformJobSweepTimedOutView(PlatformAPIView):
    def post(self, request):
        swept = job_service.sweep_timed_out()
        return envelope(data={"swept": swept})


class PlatformJobSweepStaleView(PlatformAPIView):
    def post(self, request):
        swept = job_service.sweep_stale_heartbeats()
        return envelope(data={"swept": swept})