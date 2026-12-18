from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.retention import RetentionPolicyFilter, RetentionRunFilter
from apps.configs.api.serializers.retention import RetentionApplySerializer, RetentionPolicySerializer, RetentionRunSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import RetentionPolicyNotFoundError
from apps.configs.managers.retention import RetentionPolicyManager
from apps.configs.models import RetentionPolicy, RetentionRun
from apps.configs.services.job_service import create_job


class RetentionPolicyListView(PlatformListAPIView):
    model = RetentionPolicy
    filterset_class = RetentionPolicyFilter
    serializer_class = RetentionPolicySerializer

    def get_queryset(self):
        return RetentionPolicy.objects.alive().ordered_by_priority()

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RetentionPolicySerializer(items, many=True).data})


class RetentionPolicyCreateView(PlatformAPIView):
    def post(self, request):
        serializer = RetentionPolicySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        policy = RetentionPolicyManager().create(**data)
        return envelope(data=RetentionPolicySerializer(policy).data, status_code=status.HTTP_201_CREATED)


class RetentionPolicyDetailView(PlatformAPIView):
    def get(self, request, policy_id: int):
        policy = RetentionPolicyManager().alive().filter(id=policy_id).first()
        if policy is None:
            raise RetentionPolicyNotFoundError(f"Retention policy {policy_id} not found.")
        return envelope(data=RetentionPolicySerializer(policy).data)

    def patch(self, request, policy_id: int):
        serializer = RetentionPolicySerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        manager = RetentionPolicyManager()
        policy = manager.alive().filter(id=policy_id).first()
        if policy is None:
            raise RetentionPolicyNotFoundError(f"Retention policy {policy_id} not found.")
        payload = dict(serializer.validated_data)
        if payload:
            manager.filter(id=policy_id).update(**payload)
        return envelope(data=RetentionPolicySerializer(manager.filter(id=policy_id).first()).data)

    def delete(self, request, policy_id: int):
        manager = RetentionPolicyManager()
        policy = manager.alive().filter(id=policy_id).first()
        if policy is None:
            raise RetentionPolicyNotFoundError(f"Retention policy {policy_id} not found.")
        manager.filter(id=policy_id).update(is_deleted=True, deleted_at=__import__("django.utils.timezone", fromlist=["now"]).now(), is_enabled=False)
        return envelope(data={"deleted": True})


class RetentionPolicyApplyView(PlatformAPIView):
    def post(self, request, policy_id: int):
        job = create_job(job_type="retention_prune", actor=self.get_actor(), parameters={"policy_id": policy_id, "dry_run": self.get_boolean_param("dry_run", False)})
        return envelope(data={"job_id": job.id, "status": job.status}, status_code=status.HTTP_202_ACCEPTED)


class RetentionRunListView(PlatformListAPIView):
    model = RetentionRun
    filterset_class = RetentionRunFilter
    serializer_class = RetentionRunSerializer

    def get_queryset(self):
        return RetentionRun.objects.select_related("policy").order_by("-started_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": RetentionRunSerializer(items, many=True).data})