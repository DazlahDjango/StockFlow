from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import HIGH_IMPACT_ACTIONS, SYSTEM_ONLY_ACTIONS, assert_can_perform_action, can_perform_action, is_high_impact, is_mutation, is_system_only
from apps.configs.constants import AuditAction


ACTION_DESCRIPTIONS: dict[str, str] = {
    AuditAction.MODULE_REGISTERED.value: "Register a module with the platform registry.",
    AuditAction.MODULE_SYNCED.value: "Synchronize the module registry with installed apps.",
    AuditAction.MODULE_ENABLED.value: "Enable a registered module.",
    AuditAction.MODULE_DISABLED.value: "Disable a registered module.",
    AuditAction.MODULE_MAINTENANCE_ENTERED.value: "Place a module into maintenance mode.",
    AuditAction.MODULE_MAINTENANCE_EXITED.value: "Exit module maintenance mode.",
    AuditAction.HEALTH_CHECK_RUN.value: "Execute a health probe.",
    AuditAction.HEALTH_STATE_CHANGED.value: "Health state transition recorded.",
    AuditAction.DB_INSPECTED.value: "Inspect database state.",
    AuditAction.DB_MAINTENANCE_RUN.value: "Run database maintenance.",
    AuditAction.DB_MIGRATION_RUN.value: "Apply database migrations.",
    AuditAction.DB_INTEGRITY_CHECKED.value: "Check database integrity.",
    AuditAction.DB_OPERATION_BLOCKED.value: "Block a destructive database operation.",
    AuditAction.BACKUP_CREATED.value: "Create a backup.",
    AuditAction.BACKUP_FAILED.value: "Backup execution failed.",
    AuditAction.BACKUP_VERIFIED.value: "Verify a backup.",
    AuditAction.BACKUP_VERIFICATION_FAILED.value: "Backup verification failed.",
    AuditAction.BACKUP_PRUNED.value: "Prune expired backups.",
    AuditAction.BACKUP_CHAIN_BROKEN.value: "Backup chain detected as broken.",
    AuditAction.STORAGE_BACKEND_CREATED.value: "Create a storage backend.",
    AuditAction.STORAGE_BACKEND_UPDATED.value: "Update a storage backend.",
    AuditAction.STORAGE_BACKEND_DELETED.value: "Delete a storage backend.",
    AuditAction.STORAGE_BACKEND_TESTED.value: "Test a storage backend.",
    AuditAction.RETENTION_POLICY_CREATED.value: "Create a retention policy.",
    AuditAction.RETENTION_POLICY_UPDATED.value: "Update a retention policy.",
    AuditAction.RETENTION_POLICY_APPLIED.value: "Apply a retention policy.",
    AuditAction.RECOVERY_PLAN_CREATED.value: "Create a recovery plan.",
    AuditAction.RECOVERY_PLAN_UPDATED.value: "Update a recovery plan.",
    AuditAction.RECOVERY_STARTED.value: "Start a recovery operation.",
    AuditAction.RECOVERY_SUCCEEDED.value: "Recovery completed successfully.",
    AuditAction.RECOVERY_FAILED.value: "Recovery failed.",
    AuditAction.RECOVERY_ROLLED_BACK.value: "Recovery rolled back.",
    AuditAction.RECOVERY_PROMOTED.value: "Restore promoted to target.",
    AuditAction.TENANT_RESTORE_STARTED.value: "Start a tenant restore.",
    AuditAction.TENANT_RESTORE_SUCCEEDED.value: "Tenant restore completed.",
    AuditAction.TENANT_RESTORE_FAILED.value: "Tenant restore failed.",
    AuditAction.DR_DRILL_STARTED.value: "Start a disaster recovery drill.",
    AuditAction.DR_DRILL_SUCCEEDED.value: "DR drill completed successfully.",
    AuditAction.DR_DRILL_FAILED.value: "DR drill failed.",
    AuditAction.KEY_CREATED.value: "Create an encryption key.",
    AuditAction.KEY_ROTATED.value: "Rotate an encryption key.",
    AuditAction.KEY_RETIRED.value: "Retire an encryption key.",
    AuditAction.KEY_COMPROMISED.value: "Mark a key as compromised.",
    AuditAction.KEY_DESTROYED.value: "Destroy an encryption key.",
    AuditAction.KEY_USED.value: "Use an encryption key.",
    AuditAction.KEY_BACKED_UP.value: "Back up a key.",
    AuditAction.KEY_RECOVERED.value: "Recover a key from backup.",
    AuditAction.KEY_PROVIDER_CONFIGURED.value: "Configure a key provider.",
    AuditAction.RISK_CREATED.value: "Create a risk.",
    AuditAction.RISK_UPDATED.value: "Update a risk.",
    AuditAction.RISK_ASSESSED.value: "Run a risk assessment.",
    AuditAction.RISK_SIGNAL_RAISED.value: "Raise a risk signal.",
    AuditAction.RISK_MITIGATION_ADDED.value: "Add a mitigation action.",
    AuditAction.SETTING_CREATED.value: "Create a setting definition.",
    AuditAction.SETTING_UPDATED.value: "Update a setting value.",
    AuditAction.SETTING_DELETED.value: "Delete a setting value.",
    AuditAction.SETTING_READ.value: "Read a setting value.",
    AuditAction.FEATURE_FLAG_CREATED.value: "Create a feature flag.",
    AuditAction.FEATURE_FLAG_UPDATED.value: "Update a feature flag.",
    AuditAction.FEATURE_FLAG_TOGGLED.value: "Toggle a feature flag.",
    AuditAction.MAINTENANCE_SCHEDULED.value: "Schedule a maintenance window.",
    AuditAction.MAINTENANCE_STARTED.value: "Start a maintenance window.",
    AuditAction.MAINTENANCE_ENDED.value: "End a maintenance window.",
    AuditAction.MAINTENANCE_CANCELLED.value: "Cancel a maintenance window.",
    AuditAction.JOB_CREATED.value: "Create a platform job.",
    AuditAction.JOB_STARTED.value: "Start a platform job.",
    AuditAction.JOB_SUCCEEDED.value: "Job completed successfully.",
    AuditAction.JOB_FAILED.value: "Job failed.",
    AuditAction.JOB_RETRIED.value: "Job retried.",
    AuditAction.JOB_CANCELLED.value: "Job cancelled.",
    AuditAction.JOB_DEAD_LETTERED.value: "Job moved to dead letter.",
    AuditAction.DRIFT_DETECTED.value: "Configuration drift detected.",
    AuditAction.CAPACITY_SNAPSHOT.value: "Capacity snapshot recorded.",
    AuditAction.UPGRADE_STARTED.value: "Start an upgrade.",
    AuditAction.UPGRADE_COMPLETED.value: "Upgrade completed.",
    AuditAction.UPGRADE_FAILED.value: "Upgrade failed.",
    AuditAction.AUDIT_CHAIN_VERIFIED.value: "Platform audit chain verified.",
    AuditAction.AUDIT_CHAIN_BROKEN.value: "Platform audit chain broken.",
    AuditAction.PLATFORM_ACCESS_GRANTED.value: "Platform access granted.",
    AuditAction.PLATFORM_ACCESS_DENIED.value: "Platform access denied.",
    AuditAction.SYSTEM_ACTOR_ACTION.value: "System actor action.",
}


def describe_action(action: str) -> str:
    return ACTION_DESCRIPTIONS.get(action, "")


def list_actions() -> list[str]:
    return list(AuditAction.values())


def list_high_impact_actions() -> list[str]:
    return sorted(HIGH_IMPACT_ACTIONS)


def list_system_only_actions() -> list[str]:
    return sorted(SYSTEM_ONLY_ACTIONS)


def action_requires_audit(action: str) -> bool:
    return is_mutation(action) or is_high_impact(action) or is_system_only(action)


def action_allowed_for_actor(actor: ConfigsActor | None, action: str) -> bool:
    return can_perform_action(actor, action)


def enforce_action(actor: ConfigsActor | None, action: str) -> None:
    assert_can_perform_action(actor, action)


def action_metadata(action: str) -> dict[str, Any]:
    return {"action": action, "description": describe_action(action), "high_impact": is_high_impact(action), "system_only": is_system_only(action), "mutation": is_mutation(action), "requires_audit": action_requires_audit(action)}