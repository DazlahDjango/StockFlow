from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import DatabaseOperationStatus
from apps.configs.managers.base import TimestampedManagerBase
from apps.configs.querysets.database import DatabaseInspectionSnapshotQuerySet, DatabaseOperationQuerySet


class DatabaseOperationManager(TimestampedManagerBase):
    def get_queryset(self) -> DatabaseOperationQuerySet:
        return DatabaseOperationQuerySet(self.model, using=self._db)

    def queued(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().queued()

    def running(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().running()

    def succeeded(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().failed()

    def blocked(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().blocked()

    def terminal(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().terminal()

    def in_flight(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().in_flight()

    def by_operation_type(self, operation_type: str) -> DatabaseOperationQuerySet:
        return self.get_queryset().by_operation_type(operation_type)

    def inspect_ops(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().inspect_ops()

    def vacuum(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().vacuum()

    def analyze(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().analyze()

    def reindex(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().reindex()

    def migrate(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().migrate()

    def integrity_check(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().integrity_check()

    def sequence_sync(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().sequence_sync()

    def slow_query_report(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().slow_query_report()

    def destructive(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().destructive()

    def non_destructive(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().non_destructive()

    def blocked_destructive(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().blocked_destructive()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_type(self, operation_type: str) -> Any:
        return self.get_queryset().latest_for_type(operation_type)

    def started_since(self, moment: Any) -> DatabaseOperationQuerySet:
        return self.get_queryset().started_since(moment)

    def completed_since(self, moment: Any) -> DatabaseOperationQuerySet:
        return self.get_queryset().completed_since(moment)

    def overdue(self, moment: Any = None) -> DatabaseOperationQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def by_actor(self, actor_id: str) -> DatabaseOperationQuerySet:
        return self.get_queryset().by_actor(actor_id)

    def with_backup_reference(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().with_backup_reference()

    def without_backup_reference(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().without_backup_reference()

    def ordered_newest(self) -> DatabaseOperationQuerySet:
        return self.get_queryset().ordered_newest()

    def enqueue(self, *, operation_type: str, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"operation_type": operation_type, "status": DatabaseOperationStatus.QUEUED.value}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def mark_running(self, operation_id: int) -> int:
        return self.filter(id=operation_id).update(status=DatabaseOperationStatus.RUNNING.value, started_at=timezone.now())

    def mark_succeeded(self, operation_id: int, *, result: dict[str, Any] | None = None) -> int:
        from apps.configs.utils import safe_json_dumps

        payload = {"status": DatabaseOperationStatus.SUCCEEDED.value, "completed_at": timezone.now()}
        if result is not None:
            payload["result_json"] = safe_json_dumps(result)
        return self.filter(id=operation_id).update(**payload)

    def mark_failed(self, operation_id: int, *, error: str) -> int:
        return self.filter(id=operation_id).update(status=DatabaseOperationStatus.FAILED.value, completed_at=timezone.now(), error_message=error)

    def mark_blocked(self, operation_id: int, *, reason: str) -> int:
        return self.filter(id=operation_id).update(status=DatabaseOperationStatus.BLOCKED.value, completed_at=timezone.now(), error_message=reason)

    def link_pre_backup(self, operation_id: int, *, backup_id: int) -> int:
        return self.filter(id=operation_id).update(pre_operation_backup_id=backup_id)

    def has_active_destructive(self) -> bool:
        return self.destructive().in_flight().exists()

    def last_successful_for_type(self, operation_type: str) -> Any:
        return self.succeeded().by_operation_type(operation_type).order_by("-completed_at", "-id").first()

    def success_rate_since(self, moment: Any) -> float:
        total = self.started_since(moment).count()
        if total == 0:
            return 0.0
        succeeded = self.succeeded().started_since(moment).count()
        return succeeded / total


class DatabaseInspectionSnapshotManager(TimestampedManagerBase):
    def get_queryset(self) -> DatabaseInspectionSnapshotQuerySet:
        return DatabaseInspectionSnapshotQuerySet(self.model, using=self._db)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def by_type(self, snapshot_type: str) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().by_type(snapshot_type)

    def capacity(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().capacity()

    def tables(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().tables()

    def indexes(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().indexes()

    def connections(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().connections()

    def locks(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().locks()

    def slow_queries(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().slow_queries()

    def migrations(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().migrations()

    def captured_since(self, moment: Any) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().captured_since(moment)

    def captured_between(self, start: Any, end: Any) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().captured_between(start, end)

    def latest_for_type(self, snapshot_type: str) -> Any:
        return self.get_queryset().latest_for_type(snapshot_type)

    def ordered_newest(self) -> DatabaseInspectionSnapshotQuerySet:
        return self.get_queryset().ordered_newest()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def record_snapshot(self, *, snapshot_type: str, payload: dict[str, Any], defaults: dict[str, Any] | None = None) -> Any:
        from apps.configs.utils import safe_json_dumps

        record = {"snapshot_type": snapshot_type, "payload_json": safe_json_dumps(payload), "captured_at": timezone.now()}
        if defaults:
            record.update(defaults)
        return self.create(**record)

    def latest_payload(self, snapshot_type: str) -> dict[str, Any]:
        from apps.configs.utils import safe_json_loads

        snapshot = self.latest_for_type(snapshot_type)
        if snapshot is None:
            return {}
        return safe_json_loads(getattr(snapshot, "payload_json", "{}"), default={}) or {}

    def capacity_trend_since(self, moment: Any, *, limit: int = 100) -> list[tuple[Any, int]]:
        return list(self.capacity().captured_since(moment).order_by("-captured_at").values_list("captured_at", "size_bytes")[:limit])