from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults
from apps.configs.exceptions import DatabaseOperationError
from apps.configs.services.audit import emit_success
from apps.configs.services.database import full_inspection, latest_capacity_snapshot, list_pending_migrations, count_pending_migrations, detect_migration_conflicts, dry_run_plan, run_migrations, rollback_migration, run_vacuum, run_analyze, run_reindex, run_integrity_check, sync_sequences, integrity_summary, detect_orphaned_foreign_keys, detect_sequence_drift, get_database_size, get_current_connections, get_server_version, list_unvalidated_constraints, maintenance_capabilities


def inspect_capacity() -> dict[str, Any]:
    return {"database_size_bytes": get_database_size(), "current_connections": get_current_connections(), "server_version": get_server_version()}


def inspect_tables(*, actor: ConfigsActor, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_tables as _inspect

    result = _inspect(limit=limit)
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "tables"})
    return result


def inspect_indexes(*, actor: ConfigsActor, limit: int = ConfigDefaults.DB_INSPECT_SAMPLE_LIMIT) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_indexes as _inspect

    result = _inspect(limit=limit)
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "indexes"})
    return result


def inspect_connections(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_connections as _inspect

    result = _inspect()
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "connections"})
    return result


def inspect_locks(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_locks as _inspect

    result = _inspect()
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "locks"})
    return result


def inspect_slow_queries(*, actor: ConfigsActor, threshold_ms: int = ConfigDefaults.DB_SLOW_QUERY_THRESHOLD_MS) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_slow_queries as _inspect

    result = _inspect(threshold_ms=threshold_ms)
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "slow_queries", "threshold_ms": threshold_ms})
    return result


def inspect_migrations(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    from apps.configs.services.database.inspect import inspect_migrations as _inspect

    result = _inspect()
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "migrations"})
    return result


def inspect_all(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INSPECTED.value)
    result = full_inspection(record_snapshots=True, captured_by=actor.actor_id)
    emit_success(actor=actor, action=AuditAction.DB_INSPECTED.value, target_type="database", target_id="", parameters={"section": "all"})
    return result


def show_migrations(*, actor: ConfigsActor) -> dict[str, Any]:
    return {"pending": list_pending_migrations(), "pending_count": count_pending_migrations(), "conflicts": detect_migration_conflicts()}


def dry_run_migrations(*, actor: ConfigsActor, target_app: str | None = None) -> dict[str, Any]:
    return dry_run_plan(target_app=target_app)


def apply_migrations(*, actor: ConfigsActor, target_app: str | None = None) -> dict[str, Any]:
    return run_migrations(target_app=target_app, actor=actor)


def rollback_to_migration(*, actor: ConfigsActor, app_label: str, migration_name: str) -> dict[str, Any]:
    return rollback_migration(app_label=app_label, migration_name=migration_name, actor=actor)


def vacuum(*, actor: ConfigsActor, tables: list[str] | None = None, full: bool = False, analyze: bool = False) -> dict[str, Any]:
    return run_vacuum(tables=tables, full=full, analyze=analyze, actor=actor)


def analyze(*, actor: ConfigsActor, tables: list[str] | None = None) -> dict[str, Any]:
    return run_analyze(tables=tables, actor=actor)


def reindex(*, actor: ConfigsActor, table: str | None = None, index: str | None = None, concurrently: bool = True) -> dict[str, Any]:
    return run_reindex(table=table, index=index, concurrently=concurrently, actor=actor)


def integrity_check(*, actor: ConfigsActor) -> dict[str, Any]:
    return run_integrity_check(actor=actor)


def sync_sequence_drifts(*, actor: ConfigsActor) -> dict[str, Any]:
    return sync_sequences(actor=actor)


def detect_orphans() -> dict[str, Any]:
    return {"orphaned_foreign_keys": detect_orphaned_foreign_keys(), "sequence_drifts": detect_sequence_drift(), "unvalidated_constraints": list_unvalidated_constraints()}


def integrity_overview() -> dict[str, Any]:
    return integrity_summary()


def capabilities() -> dict[str, Any]:
    return maintenance_capabilities()


def latest_capacity() -> dict[str, Any]:
    return latest_capacity_snapshot()