from __future__ import annotations

from django.db import models

from apps.configs.constants import BackupType, ConfigDefaults, RetentionStrategy
from apps.configs.managers.retention import RetentionPolicyManager, RetentionRunManager
from apps.configs.validators import validate_retention_policy


class RetentionPolicy(models.Model):
    name = models.CharField(max_length=128, unique=True, db_index=True)
    strategy = models.CharField(max_length=16, choices=RetentionStrategy.choices())
    backup_type = models.CharField(max_length=16, choices=BackupType.choices(), blank=True, default="", db_index=True)
    target_tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    values = models.JSONField(default=dict)
    minimum_retention_days = models.PositiveIntegerField(default=0)
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    is_legal_hold = models.BooleanField(default=False, db_index=True)
    priority = models.IntegerField(default=100, db_index=True)
    next_run_at = models.DateTimeField(null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RetentionPolicyManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_retention_policy"
        verbose_name = "Retention Policy"
        verbose_name_plural = "Retention Policies"
        ordering = ("-is_primary", "-priority", "name", "id")
        constraints = [models.UniqueConstraint(fields=["name"], condition=models.Q(is_deleted=False), name="configs_unique_active_retention_name")]
        indexes = [models.Index(fields=["strategy", "is_enabled"]), models.Index(fields=["backup_type", "target_tenant_id"]), models.Index(fields=["next_run_at", "is_enabled"])]

    def __str__(self) -> str:
        return f"{self.name} ({self.strategy})"

    def clean(self) -> None:
        validate_retention_policy(self.strategy, self.values)

    def is_global(self) -> bool:
        return not self.target_tenant_id

    def applies_to_tenant(self, tenant_id: str | None) -> bool:
        if self.target_tenant_id == "":
            return True
        return self.target_tenant_id == (tenant_id or "")


class RetentionRun(models.Model):
    policy = models.ForeignKey(RetentionPolicy, on_delete=models.CASCADE, related_name="runs")
    status = models.CharField(max_length=16, default="queued", db_index=True)
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    deleted_count = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)
    error_message = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RetentionRunManager()

    class Meta:
        db_table = "configs_retention_run"
        verbose_name = "Retention Run"
        verbose_name_plural = "Retention Runs"
        ordering = ("-started_at", "-id")
        indexes = [models.Index(fields=["policy", "started_at"]), models.Index(fields=["status", "started_at"])]

    def __str__(self) -> str:
        return f"run#{self.id} for {self.policy_id} ({self.status})"