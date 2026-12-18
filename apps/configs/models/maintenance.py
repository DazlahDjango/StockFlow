from __future__ import annotations

from django.db import models

from apps.configs.constants import MaintenanceScope, MaintenanceStatus
from apps.configs.managers.maintenance import MaintenanceOperationManager, MaintenanceWindowManager, PlatformLockManager
from apps.configs.models.registry import RegisteredModule


class MaintenanceWindow(models.Model):
    scope = models.CharField(max_length=16, choices=MaintenanceScope.choices(), db_index=True)
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="maintenance_windows", null=True, blank=True)
    status = models.CharField(max_length=16, choices=MaintenanceStatus.choices(), default=MaintenanceStatus.SCHEDULED.value, db_index=True)
    starts_at = models.DateTimeField(db_index=True)
    ends_at = models.DateTimeField(db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    cancel_reason = models.TextField(blank=True, default="")
    reason = models.TextField(blank=True, default="")
    created_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = MaintenanceWindowManager()

    class Meta:
        db_table = "configs_maintenance_window"
        verbose_name = "Maintenance Window"
        verbose_name_plural = "Maintenance Windows"
        ordering = ("starts_at", "id")
        indexes = [models.Index(fields=["scope", "status"]), models.Index(fields=["starts_at", "ends_at"]), models.Index(fields=["module", "status"]), models.Index(fields=["status", "starts_at"])]

    def __str__(self) -> str:
        return f"{self.scope} window {self.starts_at} -> {self.ends_at}"

    def is_current(self) -> bool:
        from apps.configs.utils import now

        reference = now()
        return self.status == MaintenanceStatus.ACTIVE.value and self.starts_at <= reference <= self.ends_at

    def is_system_scope(self) -> bool:
        return self.scope == MaintenanceScope.SYSTEM.value

    def is_module_scope(self) -> bool:
        return self.scope == MaintenanceScope.MODULE.value


class MaintenanceOperation(models.Model):
    window = models.ForeignKey(MaintenanceWindow, on_delete=models.CASCADE, related_name="operations", null=True, blank=True)
    scope = models.CharField(max_length=16, choices=MaintenanceScope.choices(), db_index=True)
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="maintenance_operations", null=True, blank=True)
    operation_type = models.CharField(max_length=64, db_index=True)
    status = models.CharField(max_length=16, default="queued", db_index=True)
    priority_rank = models.PositiveSmallIntegerField(default=2, db_index=True)
    scheduled_at = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    timeout_at = models.DateTimeField(null=True, blank=True, db_index=True)
    outcome = models.TextField(blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    created_by = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = MaintenanceOperationManager()

    class Meta:
        db_table = "configs_maintenance_operation"
        verbose_name = "Maintenance Operation"
        verbose_name_plural = "Maintenance Operations"
        ordering = ("priority_rank", "scheduled_at", "created_at", "id")
        indexes = [models.Index(fields=["status", "scope"]), models.Index(fields=["window", "status"]), models.Index(fields=["module", "status"]), models.Index(fields=["scheduled_at", "status"])]

    def __str__(self) -> str:
        return f"{self.operation_type}#{self.id} ({self.status})"

    def is_terminal(self) -> bool:
        return self.status in ("succeeded", "failed", "cancelled")

    def is_in_flight(self) -> bool:
        return self.status in ("queued", "running")


class PlatformLock(models.Model):
    name = models.CharField(max_length=128, db_index=True)
    scope = models.CharField(max_length=16, choices=MaintenanceScope.choices(), db_index=True)
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="locks", null=True, blank=True)
    holder = models.CharField(max_length=128, db_index=True)
    is_held = models.BooleanField(default=True, db_index=True)
    acquired_at = models.DateTimeField(db_index=True)
    expires_at = models.DateTimeField(db_index=True)
    released_at = models.DateTimeField(null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PlatformLockManager()

    class Meta:
        db_table = "configs_platform_lock"
        verbose_name = "Platform Lock"
        verbose_name_plural = "Platform Locks"
        ordering = ("created_at", "id")
        indexes = [models.Index(fields=["name", "is_held"]), models.Index(fields=["scope", "is_held"]), models.Index(fields=["expires_at", "is_held"]), models.Index(fields=["holder"])]

    def __str__(self) -> str:
        return f"lock:{self.name} held={self.is_held}"

    def is_active(self) -> bool:
        from apps.configs.utils import now

        return self.is_held and self.expires_at >= now()

    def is_expired(self) -> bool:
        from apps.configs.utils import now

        return self.is_held and self.expires_at < now()