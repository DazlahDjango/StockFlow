from __future__ import annotations

from django.db import models

from apps.configs.constants import BackupScope, BackupStatus, BackupTrigger, BackupType, CompressionAlgorithm, ConfigDefaults
from apps.configs.managers.backup import BackupChainLinkManager, BackupJobManager, BackupManifestManager
from apps.configs.models.storage import StorageBackend
from apps.configs.validators import validate_checksum_algorithm, validate_compression


class BackupJob(models.Model):
    backup_type = models.CharField(max_length=16, choices=BackupType.choices(), db_index=True)
    scope = models.CharField(max_length=16, choices=BackupScope.choices(), default=BackupScope.DATABASE.value, db_index=True)
    trigger = models.CharField(max_length=32, choices=BackupTrigger.choices(), default=BackupTrigger.MANUAL.value, db_index=True)
    status = models.CharField(max_length=16, choices=BackupStatus.choices(), default=BackupStatus.QUEUED.value, db_index=True)
    compression = models.CharField(max_length=16, choices=CompressionAlgorithm.choices(), default=CompressionAlgorithm.ZSTD.value)
    checksum_algorithm = models.CharField(max_length=16, default=ConfigDefaults.CHECKSUM_ALGORITHM)
    storage_backend = models.ForeignKey(StorageBackend, on_delete=models.PROTECT, related_name="backup_jobs", null=True, blank=True)
    target_tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    parent_backup = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="children")
    root_backup = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="chain_members")
    chain_sequence = models.PositiveIntegerField(default=1)
    chain_backup_ids = models.JSONField(default=list, blank=True)
    encryption_key = models.ForeignKey("configs.EncryptionKey", on_delete=models.PROTECT, related_name="backups", null=True, blank=True)
    checksum = models.CharField(max_length=128, blank=True, default="", db_index=True)
    size_bytes = models.BigIntegerField(default=0)
    error_message = models.TextField(blank=True, default="")
    scheduled_at = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True, db_index=True)
    timeout_at = models.DateTimeField(null=True, blank=True, db_index=True)
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    created_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = BackupJobManager()

    class Meta:
        db_table = "configs_backup_job"
        verbose_name = "Backup Job"
        verbose_name_plural = "Backup Jobs"
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=["backup_type", "status"]), models.Index(fields=["scope", "status"]), models.Index(fields=["target_tenant_id", "created_at"]), models.Index(fields=["root_backup", "chain_sequence"]), models.Index(fields=["scheduled_at", "status"]), models.Index(fields=["completed_at"])]

    def __str__(self) -> str:
        return f"{self.backup_type}#{self.id} ({self.status})"

    def clean(self) -> None:
        validate_compression(self.compression)
        validate_checksum_algorithm(self.checksum_algorithm)

    def is_terminal(self) -> bool:
        return self.status in (BackupStatus.SUCCEEDED.value, BackupStatus.FAILED.value, BackupStatus.VERIFIED.value, BackupStatus.CORRUPTED.value, BackupStatus.PRUNED.value, BackupStatus.CANCELLED.value)

    def is_usable_for_restore(self) -> bool:
        return self.status in (BackupStatus.SUCCEEDED.value, BackupStatus.VERIFIED.value)

    def is_chain_root(self) -> bool:
        return self.parent_backup_id is None


class BackupManifest(models.Model):
    backup = models.ForeignKey(BackupJob, on_delete=models.CASCADE, related_name="manifests")
    storage_backend = models.ForeignKey(StorageBackend, on_delete=models.PROTECT, related_name="backup_manifests")
    object_key = models.CharField(max_length=ConfigDefaults.STORAGE_KEY_MAX_LENGTH)
    checksum = models.CharField(max_length=128, blank=True, default="")
    size_bytes = models.BigIntegerField(default=0)
    is_present = models.BooleanField(default=False, db_index=True)
    checksum_verified = models.BooleanField(default=False, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = BackupManifestManager()

    class Meta:
        db_table = "configs_backup_manifest"
        verbose_name = "Backup Manifest"
        verbose_name_plural = "Backup Manifests"
        ordering = ("backup_id", "storage_backend_id", "id")
        constraints = [models.UniqueConstraint(fields=["backup", "storage_backend"], name="configs_unique_backup_manifest")]
        indexes = [models.Index(fields=["backup", "storage_backend"]), models.Index(fields=["is_present", "checksum_verified"]), models.Index(fields=["object_key"])]

    def __str__(self) -> str:
        return f"{self.backup_id}@{self.storage_backend_id}"


class BackupChainLink(models.Model):
    root_backup = models.ForeignKey(BackupJob, on_delete=models.CASCADE, related_name="chain_root_links")
    backup = models.ForeignKey(BackupJob, on_delete=models.CASCADE, related_name="chain_links")
    parent_backup = models.ForeignKey(BackupJob, on_delete=models.SET_NULL, null=True, blank=True, related_name="child_links")
    sequence = models.PositiveIntegerField(default=1)
    depth = models.PositiveIntegerField(default=0)
    is_intact = models.BooleanField(default=True, db_index=True)
    break_reason = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = BackupChainLinkManager()

    class Meta:
        db_table = "configs_backup_chain_link"
        verbose_name = "Backup Chain Link"
        verbose_name_plural = "Backup Chain Links"
        ordering = ("root_backup_id", "sequence", "id")
        constraints = [models.UniqueConstraint(fields=["root_backup", "backup"], name="configs_unique_chain_link")]
        indexes = [models.Index(fields=["root_backup", "sequence"]), models.Index(fields=["backup", "is_intact"]), models.Index(fields=["parent_backup"])]

    def __str__(self) -> str:
        return f"chain:{self.root_backup_id}->{self.backup_id} (seq={self.sequence})"