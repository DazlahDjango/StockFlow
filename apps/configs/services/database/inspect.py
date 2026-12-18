from __future__ import annotations

from typing import Any

from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from apps.configs.constants import ConfigDefaults
from apps.configs.exceptions import DatabaseOperationError
from apps.configs.managers.database import DatabaseInspectionSnapshotManager
from apps.configs.utils import now, safe_json_dumps, sanitize_error_message


def _cursor():
    return connection.cursor()


def _table_exists(table_name: str) -> bool:
    with _cursor() as cursor:
        cursor.execute("SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s)", [table_name])
        return bool(cursor.fetchone()[0])


def get_database_size() -> int:
    with _cursor() as cursor:
        cursor.execute("SELECT pg_database_size(current_database())")
        return int(cursor.fetchone()[0] or 0)


def get_table_sizes(*, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> list[dict[str, Any]]:
    with _cursor() as cursor:
        cursor.execute("SELECT relname, pg_total_relation_size(relid) AS total_bytes, pg_table_size(relid) AS table_bytes, pg_indexes_size(relid) AS index_bytes, n_live_tup AS live_rows, n_dead_tup AS dead_rows FROM pg_stat_user_tables ORDER BY pg_total_relation_size(relid) DESC LIMIT %s", [limit])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_index_usage(*, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> list[dict[str, Any]]:
    with _cursor() as cursor:
        cursor.execute("SELECT schemaname, relname AS table_name, indexrelname AS index_name, idx_scan, idx_tup_read, idx_tup_fetch, pg_relation_size(indexrelid) AS index_bytes FROM pg_stat_user_indexes ORDER BY pg_relation_size(indexrelid) DESC LIMIT %s", [limit])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_connection_activity() -> list[dict[str, Any]]:
    with _cursor() as cursor:
        cursor.execute("SELECT pid, state, application_name, client_addr, backend_start, state_change, query_start, left(query, 512) AS query_snippet FROM pg_stat_activity WHERE datname = current_database() ORDER BY backend_start NULLS LAST")
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_locks() -> list[dict[str, Any]]:
    with _cursor() as cursor:
        cursor.execute("SELECT locktype, database, relation, mode, granted, pid FROM pg_locks WHERE database = (SELECT oid FROM pg_database WHERE datname = current_database()) ORDER BY granted, pid")
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_slow_queries(*, threshold_ms: int = ConfigDefaults.DB_SLOW_QUERY_THRESHOLD_MS, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> list[dict[str, Any]]:
    if not _table_exists("pg_stat_statements"):
        return []
    with _cursor() as cursor:
        cursor.execute("SELECT query, calls, mean_exec_time AS mean_ms, max_exec_time AS max_ms, total_exec_time AS total_ms FROM pg_stat_statements WHERE mean_exec_time >= %s ORDER BY mean_exec_time DESC LIMIT %s", [threshold_ms, limit])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_table_bloat_estimate(*, limit: int = 20) -> list[dict[str, Any]]:
    with _cursor() as cursor:
        cursor.execute("SELECT relname, n_live_tup, n_dead_tup, round(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_percent FROM pg_stat_user_tables WHERE n_live_tup + n_dead_tup > 0 ORDER BY n_dead_tup DESC LIMIT %s", [limit])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_server_version() -> str:
    with _cursor() as cursor:
        cursor.execute("SELECT version()")
        row = cursor.fetchone()
        return str(row[0]) if row else ""


def get_current_connections() -> int:
    with _cursor() as cursor:
        cursor.execute("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()")
        return int(cursor.fetchone()[0] or 0)


def inspect_capacity() -> dict[str, Any]:
    result = {"database_size_bytes": get_database_size(), "current_connections": get_current_connections(), "server_version": get_server_version(), "captured_at": now().isoformat()}
    return result


def inspect_tables(*, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> dict[str, Any]:
    return {"tables": get_table_sizes(limit=limit), "captured_at": now().isoformat()}


def inspect_indexes(*, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> dict[str, Any]:
    return {"indexes": get_index_usage(limit=limit), "captured_at": now().isoformat()}


def inspect_connections() -> dict[str, Any]:
    return {"connections": get_connection_activity(), "captured_at": now().isoformat()}


def inspect_locks() -> dict[str, Any]:
    return {"locks": get_locks(), "captured_at": now().isoformat()}


def inspect_slow_queries(*, threshold_ms: int = ConfigDefaults.DB_SLOW_QUERY_THRESHOLD_MS, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> dict[str, Any]:
    return {"threshold_ms": threshold_ms, "slow_queries": get_slow_queries(threshold_ms=threshold_ms, limit=limit), "captured_at": now().isoformat()}


def inspect_migrations() -> dict[str, Any]:
    executor = MigrationExecutor(connection)
    targets = executor.loader.graph.leaf_nodes()
    plan = executor.migration_plan(targets)
    pending = [{"app": migration.app_label, "name": migration.name} for migration, backwards in plan]
    return {"pending_migrations": pending, "pending_count": len(pending), "captured_at": now().isoformat()}


def inspect_bloat(*, limit: int = 20) -> dict[str, Any]:
    return {"bloat": get_table_bloat_estimate(limit=limit), "captured_at": now().isoformat()}


INSPECTION_SECTIONS: dict[str, Any] = {
    "capacity": inspect_capacity,
    "tables": inspect_tables,
    "indexes": inspect_indexes,
    "connections": inspect_connections,
    "locks": inspect_locks,
    "slow_queries": inspect_slow_queries,
    "migrations": inspect_migrations,
    "bloat": inspect_bloat,
}


def run_inspection(*, section: str, record_snapshot: bool = True, captured_by: str = "system", **kwargs: Any) -> dict[str, Any]:
    inspector = INSPECTION_SECTIONS.get(section)
    if inspector is None:
        raise DatabaseOperationError(f"Unknown inspection section: {section}.")
    try:
        payload = inspector(**kwargs)
    except DatabaseOperationError:
        raise
    except Exception as exc:
        raise DatabaseOperationError(f"Inspection '{section}' failed: {sanitize_error_message(exc)}.") from exc
    if record_snapshot:
        snapshot_manager = DatabaseInspectionSnapshotManager()
        size_bytes = int(payload.get("database_size_bytes", 0) or 0)
        snapshot_manager.record_snapshot(snapshot_type=section, payload=payload, defaults={"size_bytes": size_bytes, "captured_by": captured_by})
    return payload


def full_inspection(*, record_snapshots: bool = True, captured_by: str = "system") -> dict[str, Any]:
    results: dict[str, Any] = {}
    for section in INSPECTION_SECTIONS.keys():
        try:
            results[section] = run_inspection(section=section, record_snapshot=record_snapshots, captured_by=captured_by)
        except Exception as exc:
            results[section] = {"error": sanitize_error_message(exc)}
    return results


def latest_capacity_snapshot() -> dict[str, Any]:
    manager = DatabaseInspectionSnapshotManager()
    snapshot = manager.latest_for_type("capacity")
    if snapshot is None:
        return {}
    return {"captured_at": snapshot.captured_at, "payload": snapshot.payload_json, "size_bytes": snapshot.size_bytes}


def capacity_trend(*, since: Any, limit: int = 100) -> list[dict[str, Any]]:
    manager = DatabaseInspectionSnapshotManager()
    rows = manager.capacity_trend_since(since, limit=limit)
    return [{"captured_at": captured, "size_bytes": int(size)} for captured, size in rows]


def list_sections() -> list[str]:
    return sorted(INSPECTION_SECTIONS.keys())