from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response

from apps.configs.api.filters.database import DatabaseInspectionSnapshotFilter, DatabaseOperationFilter
from apps.configs.api.serializers.database import AnalyzeRequestSerializer, DatabaseInspectionSnapshotSerializer, DatabaseOperationSerializer, InspectionRequestSerializer, MigrateRequestSerializer, ReindexRequestSerializer, RollbackMigrationRequestSerializer, VacuumRequestSerializer
from apps.configs.api.views.base import PlatformAPIView, PlatformListAPIView, envelope
from apps.configs.models import DatabaseInspectionSnapshot, DatabaseOperation
from apps.configs.services import database_service


class DatabaseInspectAllView(PlatformAPIView):
    def get(self, request):
        result = database_service.inspect_all(actor=self.get_actor())
        return envelope(data=result)


class DatabaseInspectCapacityView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.inspect_capacity())


class DatabaseInspectSectionView(PlatformAPIView):
    def get(self, request, section: str):
        handler = {
            "tables": database_service.inspect_tables,
            "indexes": database_service.inspect_indexes,
            "connections": database_service.inspect_connections,
            "locks": database_service.inspect_locks,
            "slow_queries": database_service.inspect_slow_queries,
            "migrations": database_service.inspect_migrations,
        }.get(section)
        if handler is None:
            return Response({"error": {"code": "unknown_section", "message": f"Unknown inspection section '{section}'.", "status": 400}}, status=status.HTTP_400_BAD_REQUEST)
        return envelope(data=handler(actor=self.get_actor()))


class DatabaseMigrationsShowView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.show_migrations(actor=self.get_actor()))


class DatabaseMigrationsDryRunView(PlatformAPIView):
    def get(self, request):
        target_app = request.query_params.get("target_app")
        return envelope(data=database_service.dry_run_migrations(actor=self.get_actor(), target_app=target_app))


class DatabaseMigrationsApplyView(PlatformAPIView):
    def post(self, request):
        serializer = MigrateRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        target_app = serializer.validated_data.get("target_app") or None
        result = database_service.apply_migrations(actor=self.get_actor(), target_app=target_app)
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class DatabaseMigrationsRollbackView(PlatformAPIView):
    def post(self, request):
        serializer = RollbackMigrationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = database_service.rollback_to_migration(actor=self.get_actor(), app_label=serializer.validated_data["app_label"], migration_name=serializer.validated_data["migration_name"])
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class DatabaseVacuumView(PlatformAPIView):
    def post(self, request):
        serializer = VacuumRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = database_service.vacuum(actor=self.get_actor(), tables=data.get("tables") or None, full=data.get("full", False), analyze=data.get("analyze", False))
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class DatabaseAnalyzeView(PlatformAPIView):
    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        result = database_service.analyze(actor=self.get_actor(), tables=serializer.validated_data.get("tables") or None)
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class DatabaseReindexView(PlatformAPIView):
    def post(self, request):
        serializer = ReindexRequestSerializer(data=request.data or {})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        result = database_service.reindex(actor=self.get_actor(), table=data.get("table") or None, index=data.get("index") or None, concurrently=data.get("concurrently", True))
        return envelope(data=result, status_code=status.HTTP_202_ACCEPTED)


class DatabaseIntegrityCheckView(PlatformAPIView):
    def post(self, request):
        result = database_service.integrity_check(actor=self.get_actor())
        return envelope(data=result)


class DatabaseSyncSequencesView(PlatformAPIView):
    def post(self, request):
        result = database_service.sync_sequence_drifts(actor=self.get_actor())
        return envelope(data=result)


class DatabaseDetectOrphansView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.detect_orphans())


class DatabaseIntegrityOverviewView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.integrity_overview())


class DatabaseCapabilitiesView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.capabilities())


class DatabaseLatestCapacityView(PlatformAPIView):
    def get(self, request):
        return envelope(data=database_service.latest_capacity())


class DatabaseOperationListView(PlatformListAPIView):
    model = DatabaseOperation
    filterset_class = DatabaseOperationFilter
    serializer_class = DatabaseOperationSerializer

    def get_queryset(self):
        return DatabaseOperation.objects.select_related("pre_operation_backup").order_by("-created_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": DatabaseOperationSerializer(items, many=True).data})


class DatabaseInspectionSnapshotListView(PlatformListAPIView):
    model = DatabaseInspectionSnapshot
    filterset_class = DatabaseInspectionSnapshotFilter
    serializer_class = DatabaseInspectionSnapshotSerializer

    def get_queryset(self):
        return DatabaseInspectionSnapshot.objects.order_by("-captured_at", "-id")

    def get(self, request):
        items, total, page, page_size = self.paginate(self.apply_filters(self.get_queryset()))
        return Response({"count": total, "page": page, "page_size": page_size, "results": DatabaseInspectionSnapshotSerializer(items, many=True).data})