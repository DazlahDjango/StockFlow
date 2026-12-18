from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, StorageBackendStatus, StorageBackendType
from apps.configs.managers.storage import StorageBackendHealthManager, StorageBackendManager
from apps.configs.validators import validate_storage_backend_name, validate_storage_backend_type, validate_storage_uri


class StorageBackend(models.Model):
    name = models.CharField(max_length=ConfigDefaults.STORAGE_BACKEND_NAME_MAX_LENGTH, unique=True, db_index=True)
    backend_type = models.CharField(max_length=16, choices=StorageBackendType.choices(), db_index=True)
    status = models.CharField(max_length=16, choices=StorageBackendStatus.choices(), default=StorageBackendStatus.HEALTHY.value, db_index=True)
    uri = models.CharField(max_length=ConfigDefaults.STORAGE_PATH_MAX_LENGTH)
    bucket = models.CharField(max_length=128, blank=True, default="")
    region = models.CharField(max_length=64, blank=True, default="")
    endpoint_url = models.CharField(max_length=512, blank=True, default="")
    encrypted_credentials = models.TextField(blank=True, default="")
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    priority = models.IntegerField(default=100, db_index=True)
    consecutive_failures = models.PositiveIntegerField(default=0)
    last_error = models.TextField(blank=True, default="")
    last_checked_at = models.DateTimeField(null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = StorageBackendManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_storage_backend"
        verbose_name = "Storage Backend"
        verbose_name_plural = "Storage Backends"
        ordering = ("-is_primary", "priority", "name", "id")
        indexes = [models.Index(fields=["backend_type", "status"]), models.Index(fields=["is_enabled", "is_primary"]), models.Index(fields=["priority", "name"])]
        constraints = [models.UniqueConstraint(fields=["name"], condition=models.Q(is_deleted=False), name="configs_unique_active_storage_name")]

    def __str__(self) -> str:
        return f"{self.name} ({self.backend_type})"

    def clean(self) -> None:
        validate_storage_backend_name(self.name)
        validate_storage_backend_type(self.backend_type)
        validate_storage_uri(self.uri, self.backend_type)

    def is_operational(self) -> bool:
        return self.is_enabled and self.status in (StorageBackendStatus.HEALTHY.value, StorageBackendStatus.DEGRADED.value)

    def has_credentials(self) -> bool:
        return bool(self.encrypted_credentials)


class StorageBackendHealth(models.Model):
    storage_backend = models.ForeignKey(StorageBackend, on_delete=models.CASCADE, related_name="health_records")
    status = models.CharField(max_length=16, choices=StorageBackendStatus.choices(), default=StorageBackendStatus.HEALTHY.value, db_index=True)
    previous_status = models.CharField(max_length=16, choices=StorageBackendStatus.choices(), blank=True, default="")
    state_changed = models.BooleanField(default=False, db_index=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True, default="")
    checked_at = models.DateTimeField(db_index=True)
    checked_by = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = StorageBackendHealthManager()

    class Meta:
        db_table = "configs_storage_backend_health"
        verbose_name = "Storage Backend Health"
        verbose_name_plural = "Storage Backend Health Records"
        ordering = ("-checked_at", "-id")
        indexes = [models.Index(fields=["storage_backend", "checked_at"]), models.Index(fields=["status", "checked_at"]), models.Index(fields=["state_changed"])]

    def __str__(self) -> str:
        return f"{self.storage_backend.name}={self.status}"