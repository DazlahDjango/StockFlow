from __future__ import annotations

from enum import Enum


class StrEnum(str, Enum):
    def __str__(self) -> str:
        return self.value

    @classmethod
    def values(cls) -> tuple[str, ...]:
        return tuple(member.value for member in cls)

    @classmethod
    def choices(cls) -> tuple[tuple[str, str], ...]:
        return tuple((member.value, member.name.replace("_", " ").title()) for member in cls)

    @classmethod
    def contains(cls, value: object) -> bool:
        return isinstance(value, str) and value in cls.values()


class ModuleStatus(StrEnum):
    REGISTERED = "registered"
    ENABLED = "enabled"
    DISABLED = "disabled"
    MAINTENANCE = "maintenance"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


class ModuleCategory(StrEnum):
    CORE = "core"
    PLATFORM = "platform"
    BUSINESS = "business"
    INTEGRATION = "integration"
    EXTERNAL = "external"


class HealthStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


class ProbeType(StrEnum):
    LIVENESS = "liveness"
    READINESS = "readiness"
    DEEP = "deep"


class BackupType(StrEnum):
    FULL = "full"
    INCREMENTAL = "incremental"
    DIFFERENTIAL = "differential"
    SYNTHETIC = "synthetic"
    CDP = "cdp"


class BackupScope(StrEnum):
    DATABASE = "database"
    CONFIG = "config"
    MEDIA = "media"
    FULL_SYSTEM = "full_system"
    TENANT = "tenant"


class BackupStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    VERIFIED = "verified"
    CORRUPTED = "corrupted"
    PRUNED = "pruned"
    CANCELLED = "cancelled"


class BackupTrigger(StrEnum):
    SCHEDULED = "scheduled"
    MANUAL = "manual"
    PRE_DESTRUCTIVE = "pre_destructive"
    PRE_UPGRADE = "pre_upgrade"
    RECOVERY_DRILL = "recovery_drill"


class CompressionAlgorithm(StrEnum):
    NONE = "none"
    GZIP = "gzip"
    ZSTD = "zstd"
    LZ4 = "lz4"


class StorageBackendType(StrEnum):
    LOCAL = "local"
    S3 = "s3"
    GCS = "gcs"
    AZURE = "azure"
    NFS = "nfs"
    TAPE = "tape"


class StorageBackendStatus(StrEnum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    DISABLED = "disabled"


class RetentionUnit(StrEnum):
    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    YEAR = "year"


class RetentionStrategy(StrEnum):
    COUNT = "count"
    AGE = "age"
    GFS = "gfs"
    SIZE = "size"


class RecoveryMode(StrEnum):
    FULL_SYSTEM = "full_system"
    PITR = "pitr"
    TENANT = "tenant"
    CONFIG = "config"
    STAGING = "staging"


class RecoveryStatus(StrEnum):
    PLANNED = "planned"
    PREFLIGHT = "preflight"
    RUNNING = "running"
    VERIFYING = "verifying"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"
    CANCELLED = "cancelled"


class RestoreTarget(StrEnum):
    PRODUCTION = "production"
    STAGING = "staging"
    SCRATCH = "scratch"


class KeyPurpose(StrEnum):
    BACKUP = "backup"
    CONFIG = "config"
    CREDENTIAL = "credential"
    FIELD = "field"
    MASTER = "master"
    DEK = "dek"
    KEK = "kek"


class KeyStatus(StrEnum):
    ACTIVE = "active"
    ROTATING = "rotating"
    RETIRED = "retired"
    COMPROMISED = "compromised"
    DESTROYED = "destroyed"


class KeyProviderType(StrEnum):
    LOCAL_CRYPTO = "local_crypto"
    AWS_KMS = "aws_kms"
    GCP_KMS = "gcp_kms"
    AZURE_KV = "azure_kv"
    VAULT = "vault"


class KeyAlgorithm(StrEnum):
    AES_256_GCM = "aes_256_gcm"
    FERNET = "fernet"
    CHACHA20_POLY1305 = "chacha20_poly1305"


class KeyRotationTrigger(StrEnum):
    SCHEDULED = "scheduled"
    MANUAL = "manual"
    EXPIRY = "expiry"
    COMPROMISE = "compromise"
    POLICY = "policy"


class RiskCategory(StrEnum):
    SECURITY = "security"
    AVAILABILITY = "availability"
    DATA_INTEGRITY = "data_integrity"
    COMPLIANCE = "compliance"
    OPERATIONAL = "operational"
    TENANT_ISOLATION = "tenant_isolation"
    CAPACITY = "capacity"
    RECOVERY = "recovery"


class RiskSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskStatus(StrEnum):
    OPEN = "open"
    MITIGATING = "mitigating"
    MITIGATED = "mitigated"
    ACCEPTED = "accepted"
    CLOSED = "closed"


class RiskSignalType(StrEnum):
    BACKUP_AGE = "backup_age"
    BACKUP_UNVERIFIED = "backup_unverified"
    BACKUP_CHAIN_BROKEN = "backup_chain_broken"
    STORAGE_UNHEALTHY = "storage_unhealthy"
    SINGLE_STORAGE_TARGET = "single_storage_target"
    KEY_EXPIRING = "key_expiring"
    KEY_ROTATION_OVERDUE = "key_rotation_overdue"
    KEY_COMPROMISED = "key_compromised"
    HEALTH_PROBE_FAILED = "health_probe_failed"
    MODULE_DEGRADED = "module_degraded"
    PENDING_MIGRATIONS = "pending_migrations"
    MIGRATION_CONFLICT = "migration_conflict"
    DR_DRILL_FAILED = "dr_drill_failed"
    DR_DRILL_OVERDUE = "dr_drill_overdue"
    ISOLATION_TEST_FAILURE = "isolation_test_failure"
    DISK_CAPACITY = "disk_capacity"
    DB_CAPACITY = "db_capacity"
    SETTINGS_DRIFT = "settings_drift"
    MAINTENANCE_OVERDUE = "maintenance_overdue"


class SettingType(StrEnum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    JSON = "json"
    ENUM = "enum"
    LIST = "list"
    DURATION = "duration"
    CRON = "cron"
    SECRET = "secret"


class SettingScope(StrEnum):
    PLATFORM = "platform"
    TENANT = "tenant"


class SettingSource(StrEnum):
    CODE_DEFAULT = "code_default"
    PLATFORM = "platform"
    TENANT = "tenant"
    ENVIRONMENT = "environment"


class FeatureFlagRollout(StrEnum):
    OFF = "off"
    ON = "on"
    ALLOWLIST = "allowlist"
    PERCENTAGE = "percentage"


class MaintenanceScope(StrEnum):
    SYSTEM = "system"
    MODULE = "module"
    DATABASE = "database"
    STORAGE = "storage"


class MaintenanceStatus(StrEnum):
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class DatabaseOperationType(StrEnum):
    INSPECT = "inspect"
    VACUUM = "vacuum"
    ANALYZE = "analyze"
    REINDEX = "reindex"
    MIGRATE = "migrate"
    INTEGRITY_CHECK = "integrity_check"
    SEQUENCE_SYNC = "sequence_sync"
    SLOW_QUERY_REPORT = "slow_query_report"


class DatabaseOperationStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    BLOCKED = "blocked"


class JobType(StrEnum):
    BACKUP = "backup"
    VERIFY_BACKUP = "verify_backup"
    PRUNE_BACKUP = "prune_backup"
    RECOVERY = "recovery"
    DR_DRILL = "dr_drill"
    KEY_ROTATION = "key_rotation"
    KEY_REWRAP = "key_rewrap"
    DATA_REENCRYPTION = "data_reencryption"
    HEALTH_CHECK = "health_check"
    RISK_SCAN = "risk_scan"
    DB_MAINTENANCE = "db_maintenance"
    DB_INSPECT = "db_inspect"
    MIGRATION = "migration"
    SETTINGS_SYNC = "settings_sync"
    DRIFT_SCAN = "drift_scan"
    CAPACITY_SCAN = "capacity_scan"
    UPGRADE = "upgrade"
    MAINTENANCE_TOGGLE = "maintenance_toggle"
    AUDIT_VERIFY = "audit_verify"
    RETENTION_PRUNE = "retention_prune"
    WAL_ARCHIVE = "wal_archive"
    CUSTOM = "custom"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RETRYING = "retrying"
    CANCELLED = "cancelled"
    DEAD_LETTER = "dead_letter"
    TIMED_OUT = "timed_out"


class JobPriority(StrEnum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class AuditOutcome(StrEnum):
    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"
    PARTIAL = "partial"


class AuditSeverity(StrEnum):
    INFO = "info"
    NOTICE = "notice"
    WARNING = "warning"
    CRITICAL = "critical"


class AuditSource(StrEnum):
    API = "api"
    CLI = "cli"
    SCHEDULED = "scheduled"
    TASK = "task"
    SYSTEM = "system"
    SIGNAL = "signal"


class AuditAction(StrEnum):
    MODULE_REGISTERED = "module_registered"
    MODULE_SYNCED = "module_synced"
    MODULE_ENABLED = "module_enabled"
    MODULE_DISABLED = "module_disabled"
    MODULE_MAINTENANCE_ENTERED = "module_maintenance_entered"
    MODULE_MAINTENANCE_EXITED = "module_maintenance_exited"
    HEALTH_CHECK_RUN = "health_check_run"
    HEALTH_STATE_CHANGED = "health_state_changed"
    DB_INSPECTED = "db_inspected"
    DB_MAINTENANCE_RUN = "db_maintenance_run"
    DB_MIGRATION_RUN = "db_migration_run"
    DB_INTEGRITY_CHECKED = "db_integrity_checked"
    DB_OPERATION_BLOCKED = "db_operation_blocked"
    BACKUP_CREATED = "backup_created"
    BACKUP_FAILED = "backup_failed"
    BACKUP_VERIFIED = "backup_verified"
    BACKUP_VERIFICATION_FAILED = "backup_verification_failed"
    BACKUP_PRUNED = "backup_pruned"
    BACKUP_CHAIN_BROKEN = "backup_chain_broken"
    STORAGE_BACKEND_CREATED = "storage_backend_created"
    STORAGE_BACKEND_UPDATED = "storage_backend_updated"
    STORAGE_BACKEND_DELETED = "storage_backend_deleted"
    STORAGE_BACKEND_TESTED = "storage_backend_tested"
    RETENTION_POLICY_CREATED = "retention_policy_created"
    RETENTION_POLICY_UPDATED = "retention_policy_updated"
    RETENTION_POLICY_APPLIED = "retention_policy_applied"
    RECOVERY_PLAN_CREATED = "recovery_plan_created"
    RECOVERY_PLAN_UPDATED = "recovery_plan_updated"
    RECOVERY_STARTED = "recovery_started"
    RECOVERY_SUCCEEDED = "recovery_succeeded"
    RECOVERY_FAILED = "recovery_failed"
    RECOVERY_ROLLED_BACK = "recovery_rolled_back"
    RECOVERY_PROMOTED = "recovery_promoted"
    TENANT_RESTORE_STARTED = "tenant_restore_started"
    TENANT_RESTORE_SUCCEEDED = "tenant_restore_succeeded"
    TENANT_RESTORE_FAILED = "tenant_restore_failed"
    DR_DRILL_STARTED = "dr_drill_started"
    DR_DRILL_SUCCEEDED = "dr_drill_succeeded"
    DR_DRILL_FAILED = "dr_drill_failed"
    KEY_CREATED = "key_created"
    KEY_ROTATED = "key_rotated"
    KEY_RETIRED = "key_retired"
    KEY_COMPROMISED = "key_compromised"
    KEY_DESTROYED = "key_destroyed"
    KEY_USED = "key_used"
    KEY_BACKED_UP = "key_backed_up"
    KEY_RECOVERED = "key_recovered"
    KEY_PROVIDER_CONFIGURED = "key_provider_configured"
    RISK_CREATED = "risk_created"
    RISK_UPDATED = "risk_updated"
    RISK_ASSESSED = "risk_assessed"
    RISK_SIGNAL_RAISED = "risk_signal_raised"
    RISK_MITIGATION_ADDED = "risk_mitigation_added"
    SETTING_CREATED = "setting_created"
    SETTING_UPDATED = "setting_updated"
    SETTING_DELETED = "setting_deleted"
    SETTING_READ = "setting_read"
    FEATURE_FLAG_CREATED = "feature_flag_created"
    FEATURE_FLAG_UPDATED = "feature_flag_updated"
    FEATURE_FLAG_TOGGLED = "feature_flag_toggled"
    MAINTENANCE_SCHEDULED = "maintenance_scheduled"
    MAINTENANCE_STARTED = "maintenance_started"
    MAINTENANCE_ENDED = "maintenance_ended"
    MAINTENANCE_CANCELLED = "maintenance_cancelled"
    JOB_CREATED = "job_created"
    JOB_STARTED = "job_started"
    JOB_SUCCEEDED = "job_succeeded"
    JOB_FAILED = "job_failed"
    JOB_RETRIED = "job_retried"
    JOB_CANCELLED = "job_cancelled"
    JOB_DEAD_LETTERED = "job_dead_lettered"
    DRIFT_DETECTED = "drift_detected"
    CAPACITY_SNAPSHOT = "capacity_snapshot"
    UPGRADE_STARTED = "upgrade_started"
    UPGRADE_COMPLETED = "upgrade_completed"
    UPGRADE_FAILED = "upgrade_failed"
    AUDIT_CHAIN_VERIFIED = "audit_chain_verified"
    AUDIT_CHAIN_BROKEN = "audit_chain_broken"
    PLATFORM_ACCESS_GRANTED = "platform_access_granted"
    PLATFORM_ACCESS_DENIED = "platform_access_denied"
    SYSTEM_ACTOR_ACTION = "system_actor_action"


class ProbeIntervalSeconds(int, Enum):
    FAST = 15
    NORMAL = 60
    SLOW = 300
    DEEP = 900


class SystemActor:
    SYSTEM_USER_ID = "system"
    SYSTEM_EMAIL = "system@stockflow.internal"
    SYSTEM_USER_TYPE = "system"
    SYSTEM_ROLE_CODE = "SYSTEM_ADMIN"


class ConfigDefaults:
    HEALTH_HISTORY_RETENTION_DAYS = 30
    AUDIT_RETENTION_DAYS = 2555
    JOB_HISTORY_RETENTION_DAYS = 90
    RISK_ASSESSMENT_RETENTION_DAYS = 1095
    BACKUP_DEFAULT_RETENTION_DAILY = 7
    BACKUP_DEFAULT_RETENTION_WEEKLY = 4
    BACKUP_DEFAULT_RETENTION_MONTHLY = 12
    BACKUP_DEFAULT_RETENTION_YEARLY = 3
    BACKUP_DEFAULT_COMPRESSION = CompressionAlgorithm.ZSTD.value
    BACKUP_DEFAULT_CHECKSUM_ALGORITHM = "sha256"
    BACKUP_VERIFY_AFTER_CREATE = True
    BACKUP_MAX_CHAIN_DEPTH = 100
    BACKUP_MAX_CONCURRENT_PER_TARGET = 1
    BACKUP_MIN_FREE_SPACE_PERCENT = 10
    BACKUP_MIN_FREE_SPACE_BYTES = 536870912
    KEY_DEFAULT_ROTATION_DAYS = 90
    KEY_DEFAULT_EXPIRY_DAYS = 365
    KEY_ROTATION_GRACE_DAYS = 14
    KEY_MIN_MATERIAL_BYTES = 32
    KEY_CHECK_VALUE_LENGTH = 8
    KEY_MAX_VERSIONS_RETAINED = 5
    WAL_ARCHIVE_TIMEOUT_SECONDS = 60
    WAL_RETENTION_HOURS = 168
    PITR_MAX_WINDOW_HOURS = 168
    JOB_MAX_RETRIES = 5
    JOB_RETRY_BACKOFF_SECONDS = 30
    JOB_RETRY_BACKOFF_MULTIPLIER = 2
    JOB_MAX_RETRY_BACKOFF_SECONDS = 3600
    JOB_DEFAULT_TIMEOUT_SECONDS = 3600
    JOB_LONG_TIMEOUT_SECONDS = 86400
    MAINTENANCE_DEFAULT_WINDOW_MINUTES = 60
    MAINTENANCE_LOCK_TTL_SECONDS = 7200
    SETTINGS_CACHE_TTL_SECONDS = 300
    SETTINGS_MAX_VALUE_BYTES = 1048576
    DB_SLOW_QUERY_THRESHOLD_MS = 500
    DB_INSPECT_SAMPLE_LIMIT = 100
    DB_LOCK_TIMEOUT_SECONDS = 30
    DB_STATEMENT_TIMEOUT_SECONDS = 300
    HEALTH_DEGRADED_THRESHOLD_RATIO = 0.5
    HEALTH_CRITICAL_THRESHOLD_RATIO = 0.25
    RISK_SCORE_LIKELIHOOD_MIN = 1
    RISK_SCORE_LIKELIHOOD_MAX = 5
    RISK_SCORE_IMPACT_MIN = 1
    RISK_SCORE_IMPACT_MAX = 5
    RISK_CRITICAL_THRESHOLD = 20
    RISK_HIGH_THRESHOLD = 12
    RISK_MEDIUM_THRESHOLD = 6
    RISK_AUTO_CLOSE_DAYS = 30
    DR_DRILL_INTERVAL_DAYS = 90
    DR_DRILL_MAX_AGE_DAYS = 120
    TAPE_MANIFEST_PREFIX = "tape-manifests"
    AUDIT_HASH_ALGORITHM = "sha256"
    AUDIT_GENESIS_HASH = "0" * 64
    CHECKSUM_ALGORITHM = "sha256"
    CHECKSUM_CHUNK_BYTES = 1048576
    STORAGE_PATH_MAX_LENGTH = 1024
    STORAGE_KEY_MAX_LENGTH = 512
    STORAGE_RETRY_ATTEMPTS = 3
    STORAGE_RETRY_BACKOFF_SECONDS = 5
    STORAGE_HEALTH_TIMEOUT_SECONDS = 10
    TENANT_RESTORE_BATCH_SIZE = 1000
    TENANT_RESTORE_VALIDATE_ISOLATION = True
    CAPACITY_SNAPSHOT_INTERVAL_HOURS = 6
    DRIFT_SCAN_INTERVAL_MINUTES = 30
    UPGRADE_REQUIRE_BACKUP = True
    UPGRADE_REQUIRE_MAINTENANCE = True
    UPGRADE_REQUIRE_VERIFIED_BACKUP = True
    CRON_FIELD_COUNT = 5
    CRON_MINUTE_MIN = 0
    CRON_MINUTE_MAX = 59
    CRON_HOUR_MIN = 0
    CRON_HOUR_MAX = 23
    CRON_DOM_MIN = 1
    CRON_DOM_MAX = 31
    CRON_MONTH_MIN = 1
    CRON_MONTH_MAX = 12
    CRON_DOW_MIN = 0
    CRON_DOW_MAX = 6
    MASK_CHAR = "*"
    MASK_VISIBLE_PREFIX = 2
    MASK_VISIBLE_SUFFIX = 2
    MASK_MIN_SECRET_LENGTH = 6
    REDACTED_VALUE = "[REDACTED]"
    REDACTED_PATHS = ("password", "secret", "token", "key", "credential", "authorization", "api_key", "private")
    SETTING_KEY_PATTERN = r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$"
    SETTING_KEY_MAX_LENGTH = 128
    FEATURE_FLAG_KEY_PATTERN = r"^[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)*$"
    FEATURE_FLAG_KEY_MAX_LENGTH = 128
    STORAGE_BACKEND_NAME_PATTERN = r"^[a-zA-Z0-9][a-zA-Z0-9_.-]*$"
    STORAGE_BACKEND_NAME_MAX_LENGTH = 128
    MODULE_LABEL_PATTERN = r"^[a-z][a-z0-9_]*$"
    MODULE_LABEL_MAX_LENGTH = 64
    VERSION_PATTERN = r"^\d+\.\d+\.\d+([\-+][a-zA-Z0-9.]+)?$"
    TENANT_SLUG_PATTERN = r"^[a-z0-9][a-z0-9_-]*$"
    TENANT_SLUG_MAX_LENGTH = 63
    S3_BUCKET_PATTERN = r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$"
    GCS_BUCKET_PATTERN = r"^[a-z0-9][a-z0-9._-]{1,61}[a-z0-9]$"
    AZURE_CONTAINER_PATTERN = r"^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$"
    NFS_PATH_PREFIX = "/"
    LOCAL_PATH_PREFIX = "/"
    TAPE_LABEL_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"
    TAPE_LABEL_MAX_LENGTH = 64
    HEALTH_PROBE_DETAIL_MAX_LENGTH = 2048
    RISK_TITLE_MAX_LENGTH = 255
    RISK_DESCRIPTION_MAX_LENGTH = 4096
    JOB_ERROR_MAX_LENGTH = 4096
    AUDIT_PARAMETER_MAX_DEPTH = 8
    AUDIT_PARAMETER_MAX_BYTES = 16384
    AUDIT_CORRELATION_ID_MAX_LENGTH = 128
    AUDIT_TARGET_ID_MAX_LENGTH = 128
    AUDIT_TARGET_TYPE_MAX_LENGTH = 128
    AUDIT_IP_MAX_LENGTH = 64
    AUDIT_USER_AGENT_MAX_LENGTH = 512
    DEFAULT_TIMEZONE = "UTC"
    DEFAULT_CURRENCY = "USD"
    DEFAULT_LOCALE = "en"
    ISO_TIMESTAMP_FORMAT = "%Y-%m-%dT%H:%M:%S.%fZ"
    ISO_DATE_FORMAT = "%Y-%m-%d"
    DURATION_UNITS = ("seconds", "minutes", "hours", "days", "weeks")
    BYTE_UNITS = ("B", "KB", "MB", "GB", "TB", "PB")
    BYTE_UNIT_FACTORS = {"B": 1, "KB": 1024, "MB": 1048576, "GB": 1073741824, "TB": 1099511627776, "PB": 1125899906842624}
    ALLOWED_ENV_KEY_PREFIX = "STOCKFLOW_"
    LOCAL_MASTER_KEY_ENV = "STOCKFLOW_MASTER_KEY"
    LOCAL_MASTER_KEY_FILE_ENV = "STOCKFLOW_MASTER_KEY_FILE"
    LOCAL_MASTER_KEY_MIN_LENGTH = 32