from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.constants import AuditAction
from apps.configs.exceptions import PlatformAccessError, PlatformSuperadminRequiredError


HIGH_IMPACT_ACTIONS: frozenset[str] = frozenset({
    AuditAction.DB_MAINTENANCE_RUN.value,
    AuditAction.DB_MIGRATION_RUN.value,
    AuditAction.DB_OPERATION_BLOCKED.value,
    AuditAction.BACKUP_PRUNED.value,
    AuditAction.RECOVERY_STARTED.value,
    AuditAction.RECOVERY_PROMOTED.value,
    AuditAction.TENANT_RESTORE_STARTED.value,
    AuditAction.DR_DRILL_STARTED.value,
    AuditAction.KEY_ROTATED.value,
    AuditAction.KEY_COMPROMISED.value,
    AuditAction.KEY_DESTROYED.value,
    AuditAction.KEY_RECOVERED.value,
    AuditAction.MODULE_DISABLED.value,
    AuditAction.MODULE_MAINTENANCE_ENTERED.value,
    AuditAction.MAINTENANCE_STARTED.value,
    AuditAction.MAINTENANCE_ENDED.value,
    AuditAction.UPGRADE_STARTED.value,
    AuditAction.SETTING_DELETED.value,
    AuditAction.FEATURE_FLAG_TOGGLED.value,
})

SYSTEM_ONLY_ACTIONS: frozenset[str] = frozenset({
    AuditAction.HEALTH_CHECK_RUN.value,
    AuditAction.HEALTH_STATE_CHANGED.value,
    AuditAction.RISK_SCAN.value if hasattr(AuditAction, "RISK_SCAN") else AuditAction.RISK_ASSESSED.value,
    AuditAction.AUDIT_CHAIN_VERIFIED.value,
    AuditAction.AUDIT_CHAIN_BROKEN.value,
    AuditAction.JOB_CREATED.value,
    AuditAction.JOB_STARTED.value,
    AuditAction.JOB_SUCCEEDED.value,
    AuditAction.JOB_FAILED.value,
    AuditAction.JOB_RETRIED.value,
    AuditAction.JOB_DEAD_LETTERED.value,
    AuditAction.DRIFT_DETECTED.value,
    AuditAction.CAPACITY_SNAPSHOT.value,
    AuditAction.SYSTEM_ACTOR_ACTION.value,
    AuditAction.BACKUP_CREATED.value,
    AuditAction.BACKUP_FAILED.value,
    AuditAction.BACKUP_VERIFIED.value,
    AuditAction.BACKUP_VERIFICATION_FAILED.value,
    AuditAction.WAL_ARCHIVE.value if hasattr(AuditAction, "WAL_ARCHIVE") else AuditAction.SYSTEM_ACTOR_ACTION.value,
})

MUTATION_PREFIXES: tuple[str, ...] = ("module_", "db_", "backup_", "storage_", "retention_", "recovery_", "tenant_restore_", "dr_drill_", "key_", "risk_", "setting_", "feature_flag_", "maintenance_", "job_", "upgrade_")


def is_high_impact(action: str) -> bool:
    return action in HIGH_IMPACT_ACTIONS


def is_system_only(action: str) -> bool:
    return action in SYSTEM_ONLY_ACTIONS


def is_mutation(action: str) -> bool:
    return any(action.startswith(prefix) for prefix in MUTATION_PREFIXES)


def can_perform_action(actor: ConfigsActor | None, action: str) -> bool:
    if actor is None:
        return False
    if actor.is_system:
        return True
    if not actor.is_platform_superadmin:
        return False
    if is_system_only(action):
        return False
    return True


def assert_can_perform_action(actor: ConfigsActor | None, action: str) -> None:
    if actor is None:
        raise PlatformAccessError("Actor context is required.")
    if actor.is_system:
        return
    if not actor.is_platform_superadmin:
        raise PlatformSuperadminRequiredError("Platform superadmin privileges are required.")
    if is_system_only(action):
        raise PlatformAccessError(f"Action '{action}' is reserved for the system actor.")


def describe_policy() -> dict[str, Any]:
    return {"high_impact_actions": sorted(HIGH_IMPACT_ACTIONS), "system_only_actions": sorted(SYSTEM_ONLY_ACTIONS), "mutation_prefixes": list(MUTATION_PREFIXES)}