from __future__ import annotations

from typing import Any

from django.db import connection

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, DatabaseOperationStatus, DatabaseOperationType
from apps.configs.exceptions import DatabaseDestructiveOperationError, DatabaseMaintenanceLockError, DatabaseOperationError
from apps.configs.managers.database import DatabaseOperationManager
from apps.configs.managers.maintenance import PlatformLockManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.database.backup_guard import guard_destructive_operation, is_destructive
from apps.configs.utils import now, sanitize_error_message


MAINTENANCE_LOCK_NAME = "configs:database_maintenance"


def _acquire_lock(*, holder: str) -> Any:
    lock_manager = PlatformLockManager()
    lock, acquired = lock_manager.acquire(name=MAINTENANCE_LOCK_NAME, scope="database", holder=holder, ttl_seconds=ConfigDefaults.MAINTENANCE_LOCK_TTL_SECONDS, defaults={"description": "Database maintenance lock"})
    if not acquired and lock is not None and lock.holder != holder:
        raise DatabaseMaintenanceLockError(f"Database maintenance lock is held by {lock.holder}.")
    return lock


def _release_lock(*, lock_id: int) -> None:
    PlatformLockManager().release(lock_id)


def _enqueue_operation(*, operation_type: str, parameters: dict[str, Any], actor: ConfigsActor, is_destructive_flag: bool) -> Any:
    manager = DatabaseOperationManager()
    return manager.enqueue(operation_type=operation_type, defaults={"parameters": parameters, "is_destructive": is_destructive_flag, "created_by": actor.actor_id, "correlation_id": actor.correlation_id or "", "timeout_at": now() + __import__("datetime").timedelta(seconds=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)})


def _block_operation(*, operation_id: int, reason: str, actor: ConfigsActor) -> None:
    DatabaseOperationManager().mark_blocked(operation_id, reason=reason)
    emit_failure(actor=actor, action=AuditAction.DB_OPERATION_BLOCKED.value, target_type="database_operation", target_id=str(operation_id), parameters={"reason": sanitize_error_message(reason)})


def run_vacuum(*, tables: list[str] | None = None, full: bool = False, analyze: bool = False, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MAINTENANCE_RUN.value)
    operation = _enqueue_operation(operation_type=DatabaseOperationType.VACUUM.value, parameters={"tables": tables or [], "full": full, "analyze": analyze}, actor=actor, is_destructive_flag=False)
    lock = _acquire_lock(holder=f"vacuum:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        with connection.cursor() as cursor:
            if tables:
                for table in tables:
                    _execute_vacuum(cursor, table, full=full, analyze=analyze)
            else:
                statement = "VACUUM"
                if full:
                    statement += " FULL"
                if analyze:
                    statement += " ANALYZE"
                cursor.execute(statement)
        DatabaseOperationManager().mark_succeeded(operation.id, result={"tables": tables or [], "full": full, "analyze": analyze})
        emit_success(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.VACUUM.value, "tables": tables or [], "full": full, "analyze": analyze})
        return {"operation_id": operation.id, "operation_type": DatabaseOperationType.VACUUM.value, "status": DatabaseOperationStatus.SUCCEEDED.value}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.VACUUM.value, "error": sanitize_error_message(exc)})
        raise DatabaseOperationError(f"VACUUM failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def _execute_vacuum(cursor: Any, table: str, *, full: bool, analyze: bool) -> None:
    safe_table = table.replace('"', "").replace(";", "").strip()
    if not safe_table:
        raise DatabaseOperationError("Table name is empty.")
    statement = f'VACUUM{" FULL" if full else ""}{" ANALYZE" if analyze else ""} "{safe_table}"'
    cursor.execute(statement)


def run_analyze(*, tables: list[str] | None = None, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MAINTENANCE_RUN.value)
    operation = _enqueue_operation(operation_type=DatabaseOperationType.ANALYZE.value, parameters={"tables": tables or []}, actor=actor, is_destructive_flag=False)
    lock = _acquire_lock(holder=f"analyze:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        with connection.cursor() as cursor:
            if tables:
                for table in tables:
                    safe_table = table.replace('"', "").replace(";", "").strip()
                    if not safe_table:
                        raise DatabaseOperationError("Table name is empty.")
                    cursor.execute(f'ANALYZE "{safe_table}"')
            else:
                cursor.execute("ANALYZE")
        DatabaseOperationManager().mark_succeeded(operation.id, result={"tables": tables or []})
        emit_success(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.ANALYZE.value, "tables": tables or []})
        return {"operation_id": operation.id, "operation_type": DatabaseOperationType.ANALYZE.value, "status": DatabaseOperationStatus.SUCCEEDED.value}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.ANALYZE.value, "error": sanitize_error_message(exc)})
        raise DatabaseOperationError(f"ANALYZE failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def run_reindex(*, table: str | None = None, index: str | None = None, concurrently: bool = True, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MAINTENANCE_RUN.value)
    if not table and not index:
        raise DatabaseOperationError("REINDEX requires either a table or an index.")
    operation = _enqueue_operation(operation_type=DatabaseOperationType.REINDEX.value, parameters={"table": table, "index": index, "concurrently": concurrently}, actor=actor, is_destructive_flag=True)
    try:
        guard_destructive_operation(operation_type=DatabaseOperationType.REINDEX.value, database_operation_id=operation.id)
    except Exception as exc:
        _block_operation(operation_id=operation.id, reason=sanitize_error_message(exc), actor=actor)
        raise
    lock = _acquire_lock(holder=f"reindex:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        with connection.cursor() as cursor:
            if concurrently:
                cursor.execute("SET statement_timeout = %s", [ConfigDefaults.DB_STATEMENT_TIMEOUT_SECONDS * 1000])
            if index:
                safe_index = index.replace('"', "").replace(";", "").strip()
                if not safe_index:
                    raise DatabaseOperationError("Index name is empty.")
                statement = f'REINDEX INDEX{" CONCURRENTLY" if concurrently else ""} "{safe_index}"'
                cursor.execute(statement)
            else:
                safe_table = (table or "").replace('"', "").replace(";", "").strip()
                if not safe_table:
                    raise DatabaseOperationError("Table name is empty.")
                statement = f'REINDEX TABLE{" CONCURRENTLY" if concurrently else ""} "{safe_table}"'
                cursor.execute(statement)
        DatabaseOperationManager().mark_succeeded(operation.id, result={"table": table, "index": index, "concurrently": concurrently})
        emit_success(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.REINDEX.value, "table": table, "index": index, "concurrently": concurrently})
        return {"operation_id": operation.id, "operation_type": DatabaseOperationType.REINDEX.value, "status": DatabaseOperationStatus.SUCCEEDED.value}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.REINDEX.value, "error": sanitize_error_message(exc)})
        raise DatabaseOperationError(f"REINDEX failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def refuse_destructive(operation_type: str) -> None:
    if is_destructive(operation_type):
        return
    raise DatabaseDestructiveOperationError(f"Operation '{operation_type}' is not classified destructive.")


def maintenance_capabilities() -> dict[str, Any]:
    return {"safe_operations": ["vacuum", "analyze"], "guarded_operations": ["reindex"], "forbidden_operations": ["drop_database", "truncate", "delete_rows", "raw_sql"], "requires_verified_backup": ["reindex"], "lock_name": MAINTENANCE_LOCK_NAME}