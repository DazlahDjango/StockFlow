from __future__ import annotations

from typing import Any

from apps.configs.constants import BackupStatus, BackupType, ConfigDefaults, DatabaseOperationType
from apps.configs.exceptions import DatabaseBackupNotVerifiedError, DatabaseBackupRequiredError, DatabaseGuardError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.managers.database import DatabaseOperationManager
from apps.configs.utils import now


DESTRUCTIVE_OPERATION_TYPES: frozenset[str] = frozenset({DatabaseOperationType.MIGRATE.value, DatabaseOperationType.REINDEX.value})
SAFE_OPERATION_TYPES: frozenset[str] = frozenset({DatabaseOperationType.INSPECT.value, DatabaseOperationType.VACUUM.value, DatabaseOperationType.ANALYZE.value, DatabaseOperationType.INTEGRITY_CHECK.value, DatabaseOperationType.SEQUENCE_SYNC.value, DatabaseOperationType.SLOW_QUERY_REPORT.value})


def is_destructive(operation_type: str) -> bool:
    return operation_type in DESTRUCTIVE_OPERATION_TYPES


def is_safe(operation_type: str) -> bool:
    return operation_type in SAFE_OPERATION_TYPES


def find_latest_verified_backup(*, backup_type: str = BackupType.FULL.value) -> Any:
    manager = BackupJobManager()
    return manager.usable_for_restore().by_type(backup_type).order_by("-verified_at", "-completed_at", "-id").first()


def assert_verified_backup_exists(*, operation_type: str, max_age_seconds: int | None = None) -> Any:
    if not is_destructive(operation_type):
        return None
    backup = find_latest_verified_backup()
    if backup is None:
        raise DatabaseBackupRequiredError(f"Operation '{operation_type}' requires a verified full backup before execution.")
    if backup.status != BackupStatus.VERIFIED.value:
        raise DatabaseBackupNotVerifiedError(f"Latest backup {backup.id} is not verified.")
    if max_age_seconds is not None:
        reference = now()
        verified_at = backup.verified_at or backup.completed_at
        if verified_at is None or (reference - verified_at).total_seconds() > max_age_seconds:
            raise DatabaseBackupNotVerifiedError(f"Latest verified backup {backup.id} is older than the allowed window.")
    return backup


def ensure_backup_for_operation(*, operation_type: str, database_operation_id: int | None = None, max_age_seconds: int | None = None) -> Any:
    backup = assert_verified_backup_exists(operation_type=operation_type, max_age_seconds=max_age_seconds)
    if backup is None:
        return None
    if database_operation_id is not None:
        DatabaseOperationManager().link_pre_backup(database_operation_id, backup_id=backup.id)
    return backup


def guard_destructive_operation(*, operation_type: str, database_operation_id: int | None = None, max_age_seconds: int | None = None) -> Any:
    if not is_destructive(operation_type):
        return None
    manager = DatabaseOperationManager()
    if manager.has_active_destructive():
        raise DatabaseGuardError("Another destructive database operation is already in flight.")
    return ensure_backup_for_operation(operation_type=operation_type, database_operation_id=database_operation_id, max_age_seconds=max_age_seconds)


def classify_operation(operation_type: str) -> str:
    if is_destructive(operation_type):
        return "destructive"
    if is_safe(operation_type):
        return "safe"
    return "unknown"


def describe_guard() -> dict[str, Any]:
    return {"destructive_operation_types": sorted(DESTRUCTIVE_OPERATION_TYPES), "safe_operation_types": sorted(SAFE_OPERATION_TYPES), "default_backup_type": BackupType.FULL.value, "min_free_space_bytes": ConfigDefaults.BACKUP_MIN_FREE_SPACE_BYTES}