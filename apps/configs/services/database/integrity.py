from __future__ import annotations

from typing import Any

from django.db import DatabaseError, connection, transaction

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, DatabaseOperationStatus, DatabaseOperationType
from apps.configs.exceptions import DatabaseIntegrityError
from apps.configs.managers.database import DatabaseOperationManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.database.maintenance import _acquire_lock, _enqueue_operation, _release_lock
from apps.configs.utils import sanitize_error_message


def detect_orphaned_foreign_keys() -> list[dict[str, Any]]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT conname, conrelid::regclass AS child_table, confrelid::regclass AS parent_table, pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE contype = 'f' ORDER BY child_table")
        columns = [col[0] for col in cursor.description]
        foreign_keys = [dict(zip(columns, row)) for row in cursor.fetchall()]
    orphans: list[dict[str, Any]] = []
    for fk in foreign_keys:
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = %s AND NOT convalidated)", [fk["conname"]])
                is_unvalidated = bool(cursor.fetchone()[0])
        except Exception:
            is_unvalidated = False
        if is_unvalidated:
            orphans.append({"constraint": fk["conname"], "child_table": str(fk["child_table"]), "parent_table": str(fk["parent_table"]), "reason": "constraint_not_validated"})
    return orphans


def detect_sequence_drift() -> list[dict[str, Any]]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT table_name, column_name, column_default FROM information_schema.columns WHERE table_schema = current_schema() AND column_default LIKE 'nextval%%' ORDER BY table_name, column_name")
        sequences = [{"table_name": row[0], "column_name": row[1], "column_default": row[2]} for row in cursor.fetchall()]
    drifts: list[dict[str, Any]] = []
    for item in sequences:
        table = item["table_name"].replace('"', "")
        column = item["column_name"].replace('"', "")
        sequence_name = item["column_default"].split("'")[1] if "'" in item["column_default"] else ""
        if not sequence_name:
            continue
        try:
            with connection.cursor() as cursor:
                cursor.execute(f'SELECT COALESCE(MAX("{column}"), 0) FROM "{table}"')
                max_value = int(cursor.fetchone()[0] or 0)
                cursor.execute("SELECT last_value FROM " + sequence_name)
                last_value = int(cursor.fetchone()[0] or 0)
            if last_value < max_value:
                drifts.append({"table_name": table, "column_name": column, "sequence_name": sequence_name, "max_value": max_value, "last_value": last_value})
        except Exception:
            continue
    return drifts


def sync_sequences(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_MAINTENANCE_RUN.value)
    operation = _enqueue_operation(operation_type=DatabaseOperationType.SEQUENCE_SYNC.value, parameters={}, actor=actor, is_destructive_flag=False)
    lock = _acquire_lock(holder=f"sequence_sync:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        drifts = detect_sequence_drift()
        synced: list[dict[str, Any]] = []
        for drift in drifts:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT setval(%s, %s, true)", [drift["sequence_name"], drift["max_value"]])
                synced.append({"sequence_name": drift["sequence_name"], "new_value": drift["max_value"]})
            except Exception as exc:
                synced.append({"sequence_name": drift["sequence_name"], "error": sanitize_error_message(exc)})
        DatabaseOperationManager().mark_succeeded(operation.id, result={"synced": synced, "drift_count": len(drifts)})
        emit_success(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.SEQUENCE_SYNC.value, "synced_count": len(synced)})
        return {"operation_id": operation.id, "status": DatabaseOperationStatus.SUCCEEDED.value, "synced": synced, "drift_count": len(drifts)}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_MAINTENANCE_RUN.value, target_type="database_operation", target_id=str(operation.id), parameters={"operation_type": DatabaseOperationType.SEQUENCE_SYNC.value, "error": sanitize_error_message(exc)})
        raise DatabaseIntegrityError(f"Sequence sync failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def run_integrity_check(*, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INTEGRITY_CHECKED.value)
    operation = _enqueue_operation(operation_type=DatabaseOperationType.INTEGRITY_CHECK.value, parameters={}, actor=actor, is_destructive_flag=False)
    lock = _acquire_lock(holder=f"integrity:{operation.id}")
    try:
        DatabaseOperationManager().mark_running(operation.id)
        orphans = detect_orphaned_foreign_keys()
        drifts = detect_sequence_drift()
        result = {"orphaned_foreign_keys": orphans, "sequence_drifts": drifts, "orphan_count": len(orphans), "drift_count": len(drifts), "clean": not orphans and not drifts}
        DatabaseOperationManager().mark_succeeded(operation.id, result=result)
        emit_success(actor=actor, action=AuditAction.DB_INTEGRITY_CHECKED.value, target_type="database_operation", target_id=str(operation.id), parameters={"clean": result["clean"], "orphan_count": len(orphans), "drift_count": len(drifts)})
        return {"operation_id": operation.id, "status": DatabaseOperationStatus.SUCCEEDED.value, **result}
    except Exception as exc:
        DatabaseOperationManager().mark_failed(operation.id, error=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.DB_INTEGRITY_CHECKED.value, target_type="database_operation", target_id=str(operation.id), parameters={"error": sanitize_error_message(exc)})
        raise DatabaseIntegrityError(f"Integrity check failed: {sanitize_error_message(exc)}.") from exc
    finally:
        try:
            _release_lock(lock_id=lock.id)
        except Exception:
            pass


def list_unvalidated_constraints() -> list[dict[str, Any]]:
    with connection.cursor() as cursor:
        cursor.execute("SELECT conname, conrelid::regclass AS child_table, contype, pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE NOT convalidated ORDER BY conname")
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def validate_constraint(*, constraint_name: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.DB_INTEGRITY_CHECKED.value)
    safe_name = constraint_name.strip()
    if not safe_name:
        raise DatabaseIntegrityError("Constraint name is required.")
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT n.nspname, r.relname FROM pg_constraint c "
                    "JOIN pg_class r ON r.oid = c.conrelid "
                    "JOIN pg_namespace n ON n.oid = r.relnamespace "
                    "WHERE c.conname = %s AND NOT c.convalidated "
                    "AND c.contype IN ('f', 'c') AND c.conrelid <> 0 "
                    "ORDER BY n.nspname, r.relname",
                    [safe_name],
                )
                matches = cursor.fetchall()
                if not matches:
                    raise DatabaseIntegrityError(f"Unvalidated constraint '{safe_name}' was not found.")
                if len(matches) > 1:
                    raise DatabaseIntegrityError(f"Constraint name '{safe_name}' is ambiguous; use a unique constraint name.")
                schema_name, table_name = matches[0]
                qualified_table = f"{connection.ops.quote_name(schema_name)}.{connection.ops.quote_name(table_name)}"
                quoted_constraint = connection.ops.quote_name(safe_name)
                cursor.execute(f"ALTER TABLE {qualified_table} VALIDATE CONSTRAINT {quoted_constraint}")
    except DatabaseError as exc:
        message = sanitize_error_message(exc)
        emit_failure(actor=actor, action=AuditAction.DB_INTEGRITY_CHECKED.value, target_type="database_constraint", target_id=safe_name, parameters={"error": message})
        raise DatabaseIntegrityError(f"Constraint validation failed: {message}.") from exc
    emit_success(actor=actor, action=AuditAction.DB_INTEGRITY_CHECKED.value, target_type="database_constraint", target_id=safe_name, parameters={"schema": schema_name, "table": table_name, "validated": True})
    return {"constraint_name": safe_name, "validated": True, "message": "Constraint validated successfully."}


def integrity_summary() -> dict[str, Any]:
    orphans = detect_orphaned_foreign_keys()
    drifts = detect_sequence_drift()
    return {"orphaned_foreign_keys": orphans, "sequence_drifts": drifts, "orphan_count": len(orphans), "drift_count": len(drifts), "clean": not orphans and not drifts}