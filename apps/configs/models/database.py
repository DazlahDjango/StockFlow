from __future__ import annotations

from django.db import models

from apps.configs.constants import DatabaseOperationStatus, DatabaseOperationType
from apps.configs.managers.database import DatabaseInspectionSnapshotManager, DatabaseOperationManager
from apps.configs.models.backup import BackupJob


class DatabaseOperation(models.Model):
    operation_type = models.CharField(max_length=32, choices=DatabaseOperationType.choices(), db_index=True)
    status = models.CharField(max_length=16, choices=DatabaseOperationStatus.choices(), default=DatabaseOperationStatus.QUEUED.value, db_index=True)
    is_destructive = models.BooleanField(default=False, db_index=True)
    pre_operation_backup = models.ForeignKey(BackupJob, on_delete=models.PROTECT, related_name="authorized_db_operations", null=True, blank=True)
    parameters = models.JSONField(default=dict, blank=True)
    result_json = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    timeout_at = models.DateTimeField(null=True, blank=True, db_index=True)
    correlation_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    created_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = DatabaseOperationManager()

    class Meta:
        db_table = "configs_database_operation"
        verbose_name = "Database Operation"
        verbose_name_plural = "Database Operations"
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=["operation_type", "status"]), models.Index(fields=["is_destructive", "status"]), models.Index(fields=["created_by", "created_at"]), models.Index(fields=["status", "created_at"])]

    def __str__(self) -> str:
        return f"{self.operation_type}#{self.id} ({self.status})"

    def is_terminal(self) -> bool:
        return self.status in (DatabaseOperationStatus.SUCCEEDED.value, DatabaseOperationStatus.FAILED.value, DatabaseOperationStatus.BLOCKED.value)

    def is_in_flight(self) -> bool:
        return self.status in (DatabaseOperationStatus.QUEUED.value, DatabaseOperationStatus.RUNNING.value)

    def is_blocked(self) -> bool:
        return self.status == DatabaseOperationStatus.BLOCKED.value


class DatabaseInspectionSnapshot(models.Model):
    snapshot_type = models.CharField(max_length=32, db_index=True)
    payload_json = models.JSONField(default=dict, blank=True)
    size_bytes = models.BigIntegerField(default=0)
    captured_at = models.DateTimeField(db_index=True)
    captured_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = DatabaseInspectionSnapshotManager()

    class Meta:
        db_table = "configs_database_inspection_snapshot"
        verbose_name = "Database Inspection Snapshot"
        verbose_name_plural = "Database Inspection Snapshots"
        ordering = ("-captured_at", "-id")
        indexes = [models.Index(fields=["snapshot_type", "captured_at"]), models.Index(fields=["captured_at"])]

    def __str__(self) -> str:
        return f"{self.snapshot_type}@{self.captured_at}"