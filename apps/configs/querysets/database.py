from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import DatabaseOperationStatus
from apps.configs.querysets.base import TimestampedQuerySet


class DatabaseOperationQuerySet(TimestampedQuerySet):
    def queued(self) -> "DatabaseOperationQuerySet":
        return self.filter(status=DatabaseOperationStatus.QUEUED.value)

    def running(self) -> "DatabaseOperationQuerySet":
        return self.filter(status=DatabaseOperationStatus.RUNNING.value)

    def succeeded(self) -> "DatabaseOperationQuerySet":
        return self.filter(status=DatabaseOperationStatus.SUCCEEDED.value)

    def failed(self) -> "DatabaseOperationQuerySet":
        return self.filter(status=DatabaseOperationStatus.FAILED.value)

    def blocked(self) -> "DatabaseOperationQuerySet":
        return self.filter(status=DatabaseOperationStatus.BLOCKED.value)

    def terminal(self) -> "DatabaseOperationQuerySet":
        return self.filter(status__in=(DatabaseOperationStatus.SUCCEEDED.value, DatabaseOperationStatus.FAILED.value, DatabaseOperationStatus.BLOCKED.value))

    def in_flight(self) -> "DatabaseOperationQuerySet":
        return self.filter(status__in=(DatabaseOperationStatus.QUEUED.value, DatabaseOperationStatus.RUNNING.value))

    def by_operation_type(self, operation_type: str) -> "DatabaseOperationQuerySet":
        return self.filter(operation_type=operation_type)

    def inspect_ops(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("inspect")

    def vacuum(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("vacuum")

    def analyze(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("analyze")

    def reindex(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("reindex")

    def migrate(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("migrate")

    def integrity_check(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("integrity_check")

    def sequence_sync(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("sequence_sync")

    def slow_query_report(self) -> "DatabaseOperationQuerySet":
        return self.by_operation_type("slow_query_report")

    def destructive(self) -> "DatabaseOperationQuerySet":
        return self.filter(is_destructive=True)

    def non_destructive(self) -> "DatabaseOperationQuerySet":
        return self.filter(is_destructive=False)

    def blocked_destructive(self) -> "DatabaseOperationQuerySet":
        return self.destructive().blocked()

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_for_type(self, operation_type: str) -> Any:
        return self.by_operation_type(operation_type).order_by("-created_at", "-id").first()

    def started_since(self, moment: Any) -> "DatabaseOperationQuerySet":
        return self.filter(started_at__gte=moment)

    def completed_since(self, moment: Any) -> "DatabaseOperationQuerySet":
        return self.filter(completed_at__gte=moment)

    def overdue(self, moment: Any = None) -> "DatabaseOperationQuerySet":
        reference = moment or timezone.now()
        return self.in_flight().filter(timeout_at__isnull=False, timeout_at__lt=reference)

    def by_actor(self, actor_id: str) -> "DatabaseOperationQuerySet":
        if not actor_id:
            return self.none()
        return self.filter(created_by=actor_id)

    def with_backup_reference(self) -> "DatabaseOperationQuerySet":
        return self.filter(pre_operation_backup_id__isnull=False)

    def without_backup_reference(self) -> "DatabaseOperationQuerySet":
        return self.filter(pre_operation_backup_id__isnull=True)

    def ordered_newest(self) -> "DatabaseOperationQuerySet":
        return self.order_by("-created_at", "-id")


class DatabaseInspectionSnapshotQuerySet(TimestampedQuerySet):
    def latest(self) -> Any:
        return self.order_by("-captured_at", "-id").first()

    def by_type(self, snapshot_type: str) -> "DatabaseInspectionSnapshotQuerySet":
        return self.filter(snapshot_type=snapshot_type)

    def capacity(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("capacity")

    def tables(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("tables")

    def indexes(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("indexes")

    def connections(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("connections")

    def locks(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("locks")

    def slow_queries(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("slow_queries")

    def migrations(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.by_type("migrations")

    def captured_since(self, moment: Any) -> "DatabaseInspectionSnapshotQuerySet":
        return self.filter(captured_at__gte=moment)

    def captured_between(self, start: Any, end: Any) -> "DatabaseInspectionSnapshotQuerySet":
        return self.filter(captured_at__gte=start, captured_at__lte=end)

    def latest_for_type(self, snapshot_type: str) -> Any:
        return self.by_type(snapshot_type).order_by("-captured_at", "-id").first()

    def ordered_newest(self) -> "DatabaseInspectionSnapshotQuerySet":
        return self.order_by("-captured_at", "-id")

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(captured_at__lt=cutoff).delete()[0]