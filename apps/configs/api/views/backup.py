from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.backup import BackupChainLinkFilter, BackupJobFilter, BackupManifestFilter
from apps.configs.api.serializers.backup import BackupCancelSerializer, BackupChainLinkSerializer, BackupCreateSerializer, BackupJobSerializer, BackupManifestSerializer, BackupPruneSerializer, BackupVerifySerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.exceptions import BackupNotFoundError
from apps.configs.models import BackupChainLink, BackupJob, BackupManifest
from apps.configs.services import backup_service


class BackupJobListView(PlatformListAPIView):
    model = BackupJob
    filterset_class = BackupJobFilter
    serializer_class = BackupJobSerializer

    def get_queryset(self):
        return BackupJob.objects.select_related("storage_backend").order_by("-created_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": BackupJobSerializer(items, many=True).data})


class BackupCreateView(PlatformAPIView):
    def post(self, request):
        serializer = BackupCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = backup_service.run_backup(backup_type=data["backup_type"], actor=self.get_actor(), scope=data.get("scope", "database"), target_tenant_id=data.get("target_tenant_id", ""), parent_backup_id=data.get("parent_backup_id"), storage_backend_ids=data.get("storage_backend_ids"), verify=data.get("verify", True))
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class BackupDetailView(PlatformAPIView):
    def get(self, request, backup_id: int):
        return envelope(data=backup_service.get_backup(backup_id=backup_id))


class BackupVerifyView(PlatformAPIView):
    def post(self, request, backup_id: int):
        result = backup_service.verify_backup(backup_id=backup_id, actor=self.get_actor())
        return envelope(data=result)


class BackupChecksumVerifyView(PlatformAPIView):
    def post(self, request, backup_id: int):
        result = backup_service.verify_checksums(backup_id=backup_id, actor=self.get_actor())
        return envelope(data=result)


class BackupCancelView(PlatformAPIView):
    def post(self, request, backup_id: int):
        serializer = BackupCancelSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = backup_service.cancel_running_backup(backup_id=backup_id, reason=serializer.validated_data.get("reason", ""), actor=self.get_actor())
        return envelope(data=result)


class BackupRetryView(PlatformAPIView):
    def post(self, request, backup_id: int):
        result = backup_service.retry_backup(backup_id=backup_id, actor=self.get_actor())
        return envelope(data=result, status_code=status.HTTP_201_CREATED)


class BackupManifestsView(PlatformAPIView):
    def get(self, request, backup_id: int):
        return envelope(data={"results": backup_service.backup_manifests(backup_id=backup_id)})


class BackupChainView(PlatformAPIView):
    def get(self, request, backup_id: int):
        return envelope(data={"chain": backup_service.chain_for_backup(backup_id=backup_id)})


class BackupChainValidateView(PlatformAPIView):
    def get(self, request, backup_id: int):
        return envelope(data=backup_service.validate_backup_chain(backup_id=backup_id))


class BackupPruneView(PlatformAPIView):
    def post(self, request):
        serializer = BackupPruneSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = backup_service.prune_backups(actor=self.get_actor(), dry_run=serializer.validated_data.get("dry_run", True), older_than_days=serializer.validated_data.get("older_than_days"))
        return envelope(data=result)


class BackupPruneChainView(PlatformAPIView):
    def post(self, request, backup_id: int):
        result = backup_service.prune_single_backup_chain(backup_id=backup_id, actor=self.get_actor())
        return envelope(data=result)


class BackupSummaryView(PlatformAPIView):
    def get(self, request):
        return envelope(data=backup_service.backup_summary())


class BackupScheduleView(PlatformAPIView):
    def post(self, request):
        serializer = BackupCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = backup_service.schedule_backup(backup_type=data["backup_type"], actor=self.get_actor(), scope=data.get("scope", "database"), target_tenant_id=data.get("target_tenant_id", ""))
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class BackupLatestRestorableView(PlatformAPIView):
    def get(self, request):
        backup_type = request.query_params.get("backup_type")
        scope = request.query_params.get("scope")
        tenant_id = request.query_params.get("tenant_id")
        result = backup_service.latest_restorable_backup(backup_type=backup_type, scope=scope, tenant_id=tenant_id)
        return envelope(data=result)


class BackupManifestListView(PlatformListAPIView):
    model = BackupManifest
    filterset_class = BackupManifestFilter
    serializer_class = BackupManifestSerializer

    def get_queryset(self):
        return BackupManifest.objects.select_related("storage_backend", "backup").order_by("backup_id", "storage_backend_id", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": BackupManifestSerializer(items, many=True).data})


class BackupChainLinkListView(PlatformListAPIView):
    model = BackupChainLink
    filterset_class = BackupChainLinkFilter
    serializer_class = BackupChainLinkSerializer

    def get_queryset(self):
        return BackupChainLink.objects.order_by("root_backup_id", "sequence", "id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": BackupChainLinkSerializer(items, many=True).data})