from __future__ import annotations

from typing import Any


class ConfigsError(Exception):
    default_code = "configs_error"
    default_status = 500

    def __init__(self, message: str = "", *, code: str | None = None, status: int | None = None, context: dict[str, Any] | None = None) -> None:
        self.message = message or self.__class__.__name__
        self.code = code or self.default_code
        self.status = status if status is not None else self.default_status
        self.context = context or {}
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        return {"error": self.code, "message": self.message, "status": self.status, "context": self.context}


class ConfigurationError(ConfigsError):
    default_code = "configuration_error"
    default_status = 500


class MissingConfigurationError(ConfigurationError):
    default_code = "missing_configuration"
    default_status = 500


class InvalidConfigurationError(ConfigurationError):
    default_code = "invalid_configuration"
    default_status = 400


class PlatformAccessError(ConfigsError):
    default_code = "platform_access_denied"
    default_status = 403


class PlatformAuthenticationError(ConfigsError):
    default_code = "platform_authentication_required"
    default_status = 401


class PlatformSuperadminRequiredError(PlatformAccessError):
    default_code = "platform_superadmin_required"
    default_status = 403


class PlatformContextMissingError(PlatformAccessError):
    default_code = "platform_context_missing"
    default_status = 403


class SystemActorRequiredError(PlatformAccessError):
    default_code = "system_actor_required"
    default_status = 403


class RegistryError(ConfigsError):
    default_code = "registry_error"
    default_status = 500


class ModuleAlreadyRegisteredError(RegistryError):
    default_code = "module_already_registered"
    default_status = 409


class ModuleNotFoundError(RegistryError):
    default_code = "module_not_found"
    default_status = 404


class ModuleDependencyError(RegistryError):
    default_code = "module_dependency_error"
    default_status = 400


class ModuleDependencyCycleError(ModuleDependencyError):
    default_code = "module_dependency_cycle"
    default_status = 400


class ModuleProbeResolutionError(RegistryError):
    default_code = "module_probe_resolution_error"
    default_status = 400


class ModuleStateError(RegistryError):
    default_code = "module_state_error"
    default_status = 409


class HealthProbeError(ConfigsError):
    default_code = "health_probe_error"
    default_status = 500


class HealthProbeExecutionError(HealthProbeError):
    default_code = "health_probe_execution_error"
    default_status = 500


class HealthProbeTimeoutError(HealthProbeError):
    default_code = "health_probe_timeout"
    default_status = 504


class HealthProbeNotFoundError(HealthProbeError):
    default_code = "health_probe_not_found"
    default_status = 404


class DatabaseOperationError(ConfigsError):
    default_code = "database_operation_error"
    default_status = 500


class DatabaseGuardError(DatabaseOperationError):
    default_code = "database_guard_blocked"
    default_status = 409


class DatabaseBackupRequiredError(DatabaseGuardError):
    default_code = "database_backup_required"
    default_status = 409


class DatabaseBackupNotVerifiedError(DatabaseGuardError):
    default_code = "database_backup_not_verified"
    default_status = 409


class DatabaseDestructiveOperationError(DatabaseOperationError):
    default_code = "database_destructive_operation_denied"
    default_status = 403


class DatabaseMaintenanceLockError(DatabaseOperationError):
    default_code = "database_maintenance_lock_held"
    default_status = 409


class DatabaseMigrationError(DatabaseOperationError):
    default_code = "database_migration_error"
    default_status = 500


class DatabaseIntegrityError(DatabaseOperationError):
    default_code = "database_integrity_error"
    default_status = 500


class BackupError(ConfigsError):
    default_code = "backup_error"
    default_status = 500


class BackupChainError(BackupError):
    default_code = "backup_chain_error"
    default_status = 409


class BackupChainBrokenError(BackupChainError):
    default_code = "backup_chain_broken"
    default_status = 409


class BackupChainDepthExceededError(BackupChainError):
    default_code = "backup_chain_depth_exceeded"
    default_status = 409


class BackupNotFoundError(BackupError):
    default_code = "backup_not_found"
    default_status = 404


class BackupNotUsableError(BackupError):
    default_code = "backup_not_usable"
    default_status = 409


class BackupVerificationError(BackupError):
    default_code = "backup_verification_failed"
    default_status = 422


class BackupChecksumMismatchError(BackupVerificationError):
    default_code = "backup_checksum_mismatch"
    default_status = 422


class BackupExecutionError(BackupError):
    default_code = "backup_execution_error"
    default_status = 500


class StorageBackendError(ConfigsError):
    default_code = "storage_backend_error"
    default_status = 500


class StorageBackendNotFoundError(StorageBackendError):
    default_code = "storage_backend_not_found"
    default_status = 404


class StorageBackendUnavailableError(StorageBackendError):
    default_code = "storage_backend_unavailable"
    default_status = 503


class StorageBackendDisabledError(StorageBackendError):
    default_code = "storage_backend_disabled"
    default_status = 409


class StorageBackendConfigError(StorageBackendError):
    default_code = "storage_backend_config_error"
    default_status = 400


class StorageOperationError(StorageBackendError):
    default_code = "storage_operation_error"
    default_status = 500


class StorageObjectNotFoundError(StorageOperationError):
    default_code = "storage_object_not_found"
    default_status = 404


class StorageChecksumError(StorageOperationError):
    default_code = "storage_checksum_error"
    default_status = 422


class StorageAdapterNotImplementedError(StorageBackendError):
    default_code = "storage_adapter_not_implemented"
    default_status = 501


class RetentionError(ConfigsError):
    default_code = "retention_error"
    default_status = 500


class RetentionPolicyNotFoundError(RetentionError):
    default_code = "retention_policy_not_found"
    default_status = 404


class RetentionPolicyProtectedError(RetentionError):
    default_code = "retention_policy_protected"
    default_status = 409


class RetentionPolicyLegalHoldError(RetentionPolicyProtectedError):
    default_code = "retention_legal_hold"
    default_status = 409


class RecoveryError(ConfigsError):
    default_code = "recovery_error"
    default_status = 500


class RecoveryPlanNotFoundError(RecoveryError):
    default_code = "recovery_plan_not_found"
    default_status = 404


class RecoveryPreflightError(RecoveryError):
    default_code = "recovery_preflight_failed"
    default_status = 422


class RecoveryExecutionError(RecoveryError):
    default_code = "recovery_execution_error"
    default_status = 500


class RecoveryVerificationError(RecoveryError):
    default_code = "recovery_verification_failed"
    default_status = 422


class RecoveryPromotionError(RecoveryError):
    default_code = "recovery_promotion_error"
    default_status = 500


class RecoveryTargetConflictError(RecoveryError):
    default_code = "recovery_target_conflict"
    default_status = 409


class RecoveryActiveJobError(RecoveryError):
    default_code = "recovery_active_job_exists"
    default_status = 409


class TenantRestoreError(RecoveryError):
    default_code = "tenant_restore_error"
    default_status = 500


class TenantRestoreIsolationError(TenantRestoreError):
    default_code = "tenant_restore_isolation_error"
    default_status = 422


class TenantRestoreTargetNotFoundError(TenantRestoreError):
    default_code = "tenant_restore_target_not_found"
    default_status = 404


class PitrError(RecoveryError):
    default_code = "pitr_error"
    default_status = 500


class PitrWindowExceededError(PitrError):
    default_code = "pitr_window_exceeded"
    default_status = 422


class WalArchiveError(PitrError):
    default_code = "wal_archive_error"
    default_status = 500


class EncryptionError(ConfigsError):
    default_code = "encryption_error"
    default_status = 500


class KeyProviderError(EncryptionError):
    default_code = "key_provider_error"
    default_status = 500


class KeyProviderNotFoundError(KeyProviderError):
    default_code = "key_provider_not_found"
    default_status = 404


class KeyProviderUnavailableError(KeyProviderError):
    default_code = "key_provider_unavailable"
    default_status = 503


class KeyProviderConfigError(KeyProviderError):
    default_code = "key_provider_config_error"
    default_status = 400


class KeyProviderNotImplementedError(KeyProviderError):
    default_code = "key_provider_not_implemented"
    default_status = 501


class KeyNotFoundError(EncryptionError):
    default_code = "key_not_found"
    default_status = 404


class KeyNotUsableError(EncryptionError):
    default_code = "key_not_usable"
    default_status = 409


class KeyCompromisedError(KeyNotUsableError):
    default_code = "key_compromised"
    default_status = 409


class KeyExpiredError(KeyNotUsableError):
    default_code = "key_expired"
    default_status = 409


class KeyVersionNotFoundError(EncryptionError):
    default_code = "key_version_not_found"
    default_status = 404


class KeyRotationError(EncryptionError):
    default_code = "key_rotation_error"
    default_status = 500


class KeyRotationInProgressError(KeyRotationError):
    default_code = "key_rotation_in_progress"
    default_status = 409


class KeyRewrapError(EncryptionError):
    default_code = "key_rewrap_error"
    default_status = 500


class MasterKeyMissingError(EncryptionError):
    default_code = "master_key_missing"
    default_status = 500


class MasterKeyInsecureError(EncryptionError):
    default_code = "master_key_insecure"
    default_status = 500


class DecryptionError(EncryptionError):
    default_code = "decryption_error"
    default_status = 500


class EncryptionIntegrityError(EncryptionError):
    default_code = "encryption_integrity_error"
    default_status = 422


class RiskError(ConfigsError):
    default_code = "risk_error"
    default_status = 500


class RiskNotFoundError(RiskError):
    default_code = "risk_not_found"
    default_status = 404


class RiskScoringError(RiskError):
    default_code = "risk_scoring_error"
    default_status = 400


class RiskAssessmentError(RiskError):
    default_code = "risk_assessment_error"
    default_status = 500


class RiskMitigationError(RiskError):
    default_code = "risk_mitigation_error"
    default_status = 500

class MitigationActionError(RiskError):
    default_code = "mitigation_action_error"
    default_status = 500


class SettingsError(ConfigsError):
    default_code = "settings_error"
    default_status = 500


class SettingDefinitionNotFoundError(SettingsError):
    default_code = "setting_definition_not_found"
    default_status = 404


class SettingValidationError(SettingsError):
    default_code = "setting_validation_error"
    default_status = 400


class SettingTypeMismatchError(SettingValidationError):
    default_code = "setting_type_mismatch"
    default_status = 400


class SettingNotEditableError(SettingsError):
    default_code = "setting_not_editable"
    default_status = 403


class SettingRequiresRestartError(SettingsError):
    default_code = "setting_requires_restart"
    default_status = 202


class SecretSettingAccessError(SettingsError):
    default_code = "secret_setting_access_denied"
    default_status = 403


class FeatureFlagError(ConfigsError):
    default_code = "feature_flag_error"
    default_status = 500


class FeatureFlagNotFoundError(FeatureFlagError):
    default_code = "feature_flag_not_found"
    default_status = 404


class FeatureFlagRolloutError(FeatureFlagError):
    default_code = "feature_flag_rollout_error"
    default_status = 400


class MaintenanceError(ConfigsError):
    default_code = "maintenance_error"
    default_status = 500


class MaintenanceWindowNotFoundError(MaintenanceError):
    default_code = "maintenance_window_not_found"
    default_status = 404


class MaintenanceWindowOverlapError(MaintenanceError):
    default_code = "maintenance_window_overlap"
    default_status = 409


class MaintenanceLockError(MaintenanceError):
    default_code = "maintenance_lock_error"
    default_status = 409


class MaintenanceLockHeldError(MaintenanceLockError):
    default_code = "maintenance_lock_held"
    default_status = 409


class MaintenanceLockExpiredError(MaintenanceLockError):
    default_code = "maintenance_lock_expired"
    default_status = 409


class MaintenanceSystemScopeError(MaintenanceError):
    default_code = "maintenance_system_scope_denied"
    default_status = 409


class JobError(ConfigsError):
    default_code = "job_error"
    default_status = 500


class JobNotFoundError(JobError):
    default_code = "job_not_found"
    default_status = 404


class JobStateError(JobError):
    default_code = "job_invalid_state"
    default_status = 409


class JobTimeoutError(JobError):
    default_code = "job_timeout"
    default_status = 504


class JobIdempotencyConflictError(JobError):
    default_code = "job_idempotency_conflict"
    default_status = 409


class JobRetryExhaustedError(JobError):
    default_code = "job_retry_exhausted"
    default_status = 409


class PlatformAuditError(ConfigsError):
    default_code = "platform_audit_error"
    default_status = 500


class PlatformAuditImmutableError(PlatformAuditError):
    default_code = "platform_audit_immutable"
    default_status = 403


class PlatformAuditChainError(PlatformAuditError):
    default_code = "platform_audit_chain_broken"
    default_status = 422


class PlatformAuditSequenceError(PlatformAuditError):
    default_code = "platform_audit_sequence_error"
    default_status = 409


class DriftError(ConfigsError):
    default_code = "drift_error"
    default_status = 500


class DriftDetectedError(DriftError):
    default_code = "drift_detected"
    default_status = 409


class UpgradeError(ConfigsError):
    default_code = "upgrade_error"
    default_status = 500


class UpgradePreconditionError(UpgradeError):
    default_code = "upgrade_precondition_failed"
    default_status = 409


class UpgradeInProgressError(UpgradeError):
    default_code = "upgrade_in_progress"
    default_status = 409


def to_error_dict(error: Exception) -> dict[str, Any]:
    if isinstance(error, ConfigsError):
        return error.to_dict()
    return {"error": "unexpected_error", "message": str(error), "status": 500, "context": {}}