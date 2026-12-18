from __future__ import annotations

from django.contrib import admin

from apps.configs.models import BackupChainLink, BackupJob, BackupManifest, DatabaseInspectionSnapshot, DatabaseOperation, EncryptionKey, FeatureFlag, HealthCheckResult, HealthProbeDefinition, KeyProviderConfig, KeyRotation, KeyVersion, MaintenanceOperation, MaintenanceWindow, MitigationAction, ModuleDependency, PlatformAuditEvent, PlatformJob, PlatformLock, PlatformSetting, RecoveryPlan, RegisteredModule, RestoreJob, RestoreVerification, RetentionPolicy, RetentionRun, Risk, RiskAssessment, RiskSignal, SettingDefinition, StorageBackend, StorageBackendHealth


class PlatformAdminBase(admin.ModelAdmin):
    list_per_page = 50
    save_on_top = True
    show_full_result_count = False

    def has_add_permission(self, request, obj=None):
        return bool(getattr(request.user, "is_platform_superadmin", False))

    def has_change_permission(self, request, obj=None):
        return bool(getattr(request.user, "is_platform_superadmin", False))

    def has_delete_permission(self, request, obj=None):
        return bool(getattr(request.user, "is_platform_superadmin", False))

    def has_view_permission(self, request, obj=None):
        return bool(getattr(request.user, "is_platform_superadmin", False))

    def has_module_permission(self, request):
        return bool(getattr(request.user, "is_platform_superadmin", False))


@admin.register(RegisteredModule)
class RegisteredModuleAdmin(PlatformAdminBase):
    list_display = ("app_label", "verbose_name", "version", "category", "status", "is_core", "last_seen_at")
    list_filter = ("category", "status", "is_core")
    search_fields = ("app_label", "verbose_name", "owner")
    readonly_fields = ("registered_at", "created_at", "updated_at", "last_seen_at")
    

@admin.register(ModuleDependency)
class ModuleDependencyAdmin(PlatformAdminBase):
    list_display = ("module", "dependency", "is_required", "created_at")
    list_filter = ("is_required",)
    autocomplete_fields = ("module", "dependency")


@admin.register(HealthProbeDefinition)
class HealthProbeDefinitionAdmin(PlatformAdminBase):
    list_display = ("module", "probe_type", "interval_seconds", "timeout_seconds", "is_enabled", "next_run_at")
    list_filter = ("probe_type", "is_enabled", "is_public_safe")
    search_fields = ("module__app_label", "probe_path")
    autocomplete_fields = ("module",)


@admin.register(HealthCheckResult)
class HealthCheckResultAdmin(PlatformAdminBase):
    list_display = ("module", "probe_type", "status", "state_changed", "latency_ms", "checked_at")
    list_filter = ("status", "probe_type", "state_changed")
    search_fields = ("module__app_label",)
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "checked_at"

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(StorageBackend)
class StorageBackendAdmin(PlatformAdminBase):
    list_display = ("name", "backend_type", "status", "is_enabled", "is_primary", "priority", "consecutive_failures")
    list_filter = ("backend_type", "status", "is_enabled", "is_primary")
    search_fields = ("name", "uri", "bucket")
    readonly_fields = ("created_at", "updated_at", "deleted_at", "last_checked_at")
    exclude = ("encrypted_credentials",)


@admin.register(StorageBackendHealth)
class StorageBackendHealthAdmin(PlatformAdminBase):
    list_display = ("storage_backend", "status", "state_changed", "latency_ms", "checked_at")
    list_filter = ("status", "state_changed")
    autocomplete_fields = ("storage_backend",)
    date_hierarchy = "checked_at"

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(BackupJob)
class BackupJobAdmin(PlatformAdminBase):
    list_display = ("id", "backup_type", "scope", "status", "size_bytes", "storage_backend", "target_tenant_id", "started_at", "completed_at", "verified_at")
    list_filter = ("backup_type", "scope", "status", "trigger")
    search_fields = ("target_tenant_id", "checksum", "correlation_id")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    autocomplete_fields = ("storage_backend", "parent_backup", "root_backup", "encryption_key")


@admin.register(BackupManifest)
class BackupManifestAdmin(PlatformAdminBase):
    list_display = ("backup", "storage_backend", "object_key", "size_bytes", "is_present", "checksum_verified")
    list_filter = ("is_present", "checksum_verified")
    autocomplete_fields = ("backup", "storage_backend")


@admin.register(BackupChainLink)
class BackupChainLinkAdmin(PlatformAdminBase):
    list_display = ("root_backup", "backup", "parent_backup", "sequence", "depth", "is_intact")
    list_filter = ("is_intact",)
    autocomplete_fields = ("root_backup", "backup", "parent_backup")


@admin.register(RetentionPolicy)
class RetentionPolicyAdmin(PlatformAdminBase):
    list_display = ("name", "strategy", "backup_type", "target_tenant_id", "is_enabled", "is_primary", "priority", "next_run_at")
    list_filter = ("strategy", "is_enabled", "is_primary", "is_legal_hold")
    search_fields = ("name",)


@admin.register(RetentionRun)
class RetentionRunAdmin(PlatformAdminBase):
    list_display = ("policy", "status", "deleted_count", "error_count", "started_at", "completed_at")
    list_filter = ("status",)
    autocomplete_fields = ("policy",)

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(RecoveryPlan)
class RecoveryPlanAdmin(PlatformAdminBase):
    list_display = ("name", "mode", "target", "target_tenant_id", "is_enabled", "is_default", "is_primary", "last_drilled_at")
    list_filter = ("mode", "target", "is_enabled", "is_default")
    search_fields = ("name",)


@admin.register(RestoreJob)
class RestoreJobAdmin(PlatformAdminBase):
    list_display = ("id", "mode", "status", "target", "target_tenant_id", "source_backup", "started_at", "completed_at", "promoted_at")
    list_filter = ("mode", "status", "target")
    search_fields = ("target_tenant_id", "target_database", "correlation_id")
    autocomplete_fields = ("plan", "source_backup")
    date_hierarchy = "created_at"


@admin.register(RestoreVerification)
class RestoreVerificationAdmin(PlatformAdminBase):
    list_display = ("restore_job", "check_name", "check_type", "passed", "sequence")
    list_filter = ("passed", "check_type")
    autocomplete_fields = ("restore_job",)


@admin.register(KeyProviderConfig)
class KeyProviderConfigAdmin(PlatformAdminBase):
    list_display = ("name", "provider_type", "is_enabled", "is_primary", "is_healthy", "priority", "tenant_id")
    list_filter = ("provider_type", "is_enabled", "is_primary", "is_healthy")
    search_fields = ("name", "tenant_id")
    exclude = ("encrypted_config",)


@admin.register(EncryptionKey)
class EncryptionKeyAdmin(PlatformAdminBase):
    list_display = ("name", "purpose", "algorithm", "status", "provider_config", "tenant_id", "expires_at", "next_rotation_at")
    list_filter = ("purpose", "status", "algorithm")
    search_fields = ("name", "external_key_id", "tenant_id")
    autocomplete_fields = ("provider_config",)


@admin.register(KeyVersion)
class KeyVersionAdmin(PlatformAdminBase):
    list_display = ("encryption_key", "version_number", "is_active", "is_compromised", "retired_at")
    list_filter = ("is_active", "is_compromised")
    autocomplete_fields = ("encryption_key",)
    search_fields = ("encryption_key__name", "key_check_value")
    exclude = ("wrapped_material",)


@admin.register(KeyRotation)
class KeyRotationAdmin(PlatformAdminBase):
    list_display = ("encryption_key", "trigger", "status", "started_at", "completed_at", "rewrap_required")
    list_filter = ("trigger", "status", "rewrap_required")
    autocomplete_fields = ("encryption_key", "new_version")


@admin.register(Risk)
class RiskAdmin(PlatformAdminBase):
    list_display = ("title", "category", "severity", "score", "status", "owner_id", "is_auto_generated")
    list_filter = ("category", "severity", "status", "is_auto_generated")
    search_fields = ("title", "owner_id", "signal_type")


@admin.register(RiskSignal)
class RiskSignalAdmin(PlatformAdminBase):
    list_display = ("signal_type", "severity", "is_active", "raised_at", "resolved_at")
    list_filter = ("signal_type", "severity", "is_active")
    autocomplete_fields = ("risk",)


@admin.register(RiskAssessment)
class RiskAssessmentAdmin(PlatformAdminBase):
    list_display = ("id", "trigger", "status", "overall_severity", "open_risk_count", "assessed_at")
    list_filter = ("status", "overall_severity", "trigger")

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(MitigationAction)
class MitigationActionAdmin(PlatformAdminBase):
    list_display = ("title", "risk", "status", "owner_id", "due_at")
    list_filter = ("status",)
    autocomplete_fields = ("risk",)


@admin.register(SettingDefinition)
class SettingDefinitionAdmin(PlatformAdminBase):
    list_display = ("key", "setting_type", "scope", "is_secret", "is_enabled", "is_deprecated", "requires_restart")
    list_filter = ("setting_type", "scope", "is_secret", "is_enabled", "is_deprecated")
    search_fields = ("key",)
    autocomplete_fields = ("module",)


@admin.register(PlatformSetting)
class PlatformSettingAdmin(PlatformAdminBase):
    list_display = ("definition", "tenant_id", "source", "updated_by", "updated_at")
    list_filter = ("source",)
    search_fields = ("definition__key", "tenant_id")
    autocomplete_fields = ("definition",)


@admin.register(FeatureFlag)
class FeatureFlagAdmin(PlatformAdminBase):
    list_display = ("key", "rollout", "rollout_percentage", "is_enabled", "expires_at")
    list_filter = ("rollout", "is_enabled")
    search_fields = ("key",)


@admin.register(PlatformAuditEvent)
class PlatformAuditEventAdmin(PlatformAdminBase):
    list_display = ("sequence", "action", "actor_id", "actor_type", "outcome", "severity", "source", "occurred_at")
    list_filter = ("outcome", "severity", "source", "action")
    search_fields = ("actor_id", "action", "target_type", "target_id", "correlation_id")
    readonly_fields = ("sequence", "actor_id", "actor_type", "action", "outcome", "severity", "source", "target_type", "target_id", "correlation_id", "ip", "user_agent", "parameters", "previous_hash", "event_hash", "occurred_at", "created_at", "updated_at")
    date_hierarchy = "occurred_at"

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(MaintenanceWindow)
class MaintenanceWindowAdmin(PlatformAdminBase):
    list_display = ("scope", "module", "status", "starts_at", "ends_at", "started_at", "ended_at")
    list_filter = ("scope", "status")
    autocomplete_fields = ("module",)
    search_fields = ("reason", "module__app_label")


@admin.register(MaintenanceOperation)
class MaintenanceOperationAdmin(PlatformAdminBase):
    list_display = ("operation_type", "scope", "status", "module", "scheduled_at", "started_at", "completed_at")
    list_filter = ("scope", "status", "operation_type")
    autocomplete_fields = ("window", "module")


@admin.register(PlatformLock)
class PlatformLockAdmin(PlatformAdminBase):
    list_display = ("name", "scope", "holder", "is_held", "acquired_at", "expires_at")
    list_filter = ("scope", "is_held")
    search_fields = ("name", "holder")
    autocomplete_fields = ("module",)


@admin.register(DatabaseOperation)
class DatabaseOperationAdmin(PlatformAdminBase):
    list_display = ("id", "operation_type", "status", "is_destructive", "created_by", "started_at", "completed_at")
    list_filter = ("operation_type", "status", "is_destructive")
    search_fields = ("created_by", "correlation_id")
    autocomplete_fields = ("pre_operation_backup",)


@admin.register(DatabaseInspectionSnapshot)
class DatabaseInspectionSnapshotAdmin(PlatformAdminBase):
    list_display = ("snapshot_type", "size_bytes", "captured_at", "captured_by")
    list_filter = ("snapshot_type",)
    date_hierarchy = "captured_at"

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(PlatformJob)
class PlatformJobAdmin(PlatformAdminBase):
    list_display = ("id", "job_type", "status", "priority", "retry_count", "target_type", "target_id", "created_at")
    list_filter = ("job_type", "status", "priority")
    search_fields = ("target_id", "correlation_id", "idempotency_key")
    autocomplete_fields = ("parent_job",)
    date_hierarchy = "created_at"