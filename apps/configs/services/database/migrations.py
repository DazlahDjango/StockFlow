from __future__ import annotations

from typing import Any

from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, DatabaseOperationStatus, DatabaseOperationType
from apps.configs.exceptions import DatabaseMigrationError, DatabaseOperationError
from apps.configs.managers.database import DatabaseOperationManager
from apps.configs.managers.maintenance import PlatformLockManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.database.backup_guard import guard_destructive_operation
from apps.configs.services.database.maintenance import _acquire_lock, _block_operation, _enqueue_operation, _release_lock
from apps.configs.utils import now, sanitize_error_message


def list_pending_migrations(*, target_app: str | None = None) -> list[dict[str, Any]]:
    executor = MigrationExecutor(connection)
    targets = [node for node in executor.loader.graph.leaf_nodes() if node[0] == target_app] if target_app is not None else executor.loader.graph.leaf_nodes()
    plan = executor.migration_plan(targets)
    return [{"app": migration.app_label, "name": migration.name, "backwards": backwards} for migration, backwards in plan]


def count_pending_migrations() -> int:
    return len(list_pending_migrations())


def detect_migration_conflicts() -> list[dict[str, Any]]:
    executor = MigrationExecutor(connection)
    graph = executor.loader.graph
    conflicts: list[dict[str, Any]] = []
    for app_label in graph.app_labels:
        leaf_nodes = graph.leaf_nodes(app_label=app_label)
        if len(leaf_nodes) > 1:
            conflicts.append({"app": app_label, "leaves": [f"{app_label}.{name}" for _, name in leaf_nodes]})
    return conflicts


def applied_migrations() -> list[dict[str, Any]]:
    executor = MigrationExecutor(connection)
    applied = executor.loader.applied_migrations
    return [{"app": app_label, "name": name} for app_label, name in sorted(applied)]


def dry_run_plan(*, target_app: str | None = None) -> dict[str, Any]:
    executor = MigrationExecutor(connection)
    if target_app:
        targets = [node for node in executor.loader.graph.leaf_nodes() if node[0] == target_app]
    else:
        targets = executor.loader.graph.leaf_nodes()
    plan = executor.migration_plan(targets)
    steps = [{"app": migration.app_label, "name": migration.name, "backwards": backwards} for migration, backwards in plan]
    return {"targets": [f"{app}.{name}" for app, name in targets], "pending_count": len(steps), "steps": steps}


def run_migrations(*, target_app: str | None = None, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MIGRATION_RUN.value)
    pending = list_pending_migrations(target_app=target_app)
    if not pending:
        return {"operation_id": None, "applied": [], "pending_count": 0, "status": DatabaseOperationStatus.SUCCEEDED.value}
    operation = _enqueue_operation(operation_type=DatabaseOperationType.MIGRATE.value, parameters={"target_app": target_app}, actor=actor, is_destructive_flag=True)
    try:
        guard_destructive_operation(operation_type=DatabaseOperationType.MIGRATE.value, database_operation_id=operation.id)
    except Exception as exc:
        _block_operation(operation_id=operation.id, reason=sanitize_error_message(exc), actor=actor)
        raise
    lock = _acquire_lock(holder=f"migrate:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        if target_app:
            targets = [node for node in executor.loader.graph.leaf_nodes() if node[0] == target_app]
        else:
            targets = executor.loader.graph.leaf_nodes()
        executor.migrate(targets)
        applied = [{"app": item["app"], "name": item["name"]} for item in pending]
        DatabaseOperationManager().mark_succeeded(operation.id, result={"applied": applied, "target_app": target_app})
        emit_success(actor=actor, action=AuditAction.DB_MIGRATION_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"applied_count": len(applied), "target_app": target_app})
        return {"operation_id": operation.id, "applied": applied, "applied_count": len(applied), "status": DatabaseOperationStatus.SUCCEEDED.value}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MIGRATION_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"error": sanitize_error_message(exc), "target_app": target_app})
        raise DatabaseMigrationError(f"Migration failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def rollback_migration(*, app_label: str, migration_name: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MIGRATION_RUN.value)
    operation = _enqueue_operation(operation_type=DatabaseOperationType.MIGRATE.value, parameters={"app_label": app_label, "migration_name": migration_name, "direction": "backwards"}, actor=actor, is_destructive_flag=True)
    try:
        guard_destructive_operation(operation_type=DatabaseOperationType.MIGRATE.value, database_operation_id=operation.id)
    except Exception as exc:
        _block_operation(operation_id=operation.id, reason=sanitize_error_message(exc), actor=actor)
        raise
    lock = _acquire_lock(holder=f"migrate_rollback:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate([(app_label, migration_name)])
        DatabaseOperationManager().mark_succeeded(operation.id, result={"app_label": app_label, "migration_name": migration_name})
        emit_success(actor=actor, action=AuditAction.DB_MIGRATION_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"direction": "backwards", "app_label": app_label, "migration_name": migration_name})
        return {"operation_id": operation.id, "status": DatabaseOperationStatus.SUCCEEDED.value}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MIGRATION_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"error": sanitize_error_message(exc), "direction": "backwards"})
        raise DatabaseMigrationError(f"Rollback failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def show_migrations(*, target_app: str | None = None) -> dict[str, Any]:
    applied = applied_migrations()
    pending = list_pending_migrations()
    if target_app:
        applied = [item for item in applied if item["app"] == target_app]
        pending = [item for item in pending if item["app"] == target_app]
    return {"applied": applied, "pending": pending, "applied_count": len(applied), "pending_count": len(pending), "conflicts": detect_migration_conflicts()}


def migration_state_is_clean() -> bool:
    if count_pending_migrations() > 0:
        return False
    return not detect_migration_conflicts()