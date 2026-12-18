from __future__ import annotations

from typing import Any

from django.db.models import Count, Sum

from apps.configs.constants import BackupType
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.storage import StorageBackendManager
from apps.configs.services.database import get_database_size, get_current_connections, capacity_trend
from apps.configs.utils import human_bytes, now


def capacity_snapshot(*, actor: Any | None = None) -> dict[str, Any]:
    from apps.configs.managers.database import DatabaseInspectionSnapshotManager

    db_size = get_database_size()
    connections = get_current_connections()
    backup_manager = BackupJobManager()
    total_backup_bytes = int(backup_manager.usable_for_restore().aggregate(total=Sum("size_bytes")).get("total") or 0)
    snapshots = {"captured_at": now().isoformat(), "database_size_bytes": db_size, "database_size_human": human_bytes(db_size), "current_connections": connections, "backup_size_bytes": total_backup_bytes, "backup_size_human": human_bytes(total_backup_bytes)}
    DatabaseInspectionSnapshotManager().record_snapshot(snapshot_type="capacity", payload=snapshots, defaults={"size_bytes": db_size, "captured_by": "system"})
    return snapshots


def capacity_trend_report(*, since: Any, limit: int = 100) -> list[dict[str, Any]]:
    return capacity_trend(since=since, limit=limit)


def backup_capacity_by_type() -> list[dict[str, Any]]:
    manager = BackupJobManager()
    rows = manager.usable_for_restore().values("backup_type").annotate(total_bytes=Sum("size_bytes"), count=Count("id"))
    return [{"backup_type": row["backup_type"], "count": row["count"], "total_bytes": int(row["total_bytes"] or 0), "human": human_bytes(int(row["total_bytes"] or 0))} for row in rows]


def backup_capacity_by_storage() -> list[dict[str, Any]]:
    manager = BackupJobManager()
    rows = manager.usable_for_restore().values("storage_backend_id").annotate(total_bytes=Sum("size_bytes"), count=Count("id"))
    return [{"storage_backend_id": row["storage_backend_id"], "count": row["count"], "total_bytes": int(row["total_bytes"] or 0), "human": human_bytes(int(row["total_bytes"] or 0))} for row in rows]


def storage_backend_usage() -> list[dict[str, Any]]:
    from apps.configs.managers.backup import BackupManifestManager

    backends = list(StorageBackendManager().alive().order_by("name"))
    manifest_manager = BackupManifestManager()
    usage: list[dict[str, Any]] = []
    for backend in backends:
        total = int(manifest_manager.by_storage_backend(backend.id).present().aggregate(total=Sum("size_bytes")).get("total") or 0)
        count = manifest_manager.by_storage_backend(backend.id).present().count()
        usage.append({"storage_backend_id": backend.id, "name": backend.name, "backend_type": backend.backend_type, "objects": count, "total_bytes": total, "human": human_bytes(total)})
    return usage


def retention_forecast(*, older_than_days: int) -> dict[str, Any]:
    from apps.configs.managers.backup import BackupJobManager
    from apps.configs.utils import compute_retention_cutoff

    cutoff = compute_retention_cutoff(unit="day", amount=older_than_days)
    candidates = BackupJobManager().prune_candidates(cutoff=cutoff)
    total_bytes = int(candidates.aggregate(total=Sum("size_bytes")).get("total") or 0)
    return {"candidate_count": candidates.count(), "reclaimable_bytes": total_bytes, "reclaimable_human": human_bytes(total_bytes)}