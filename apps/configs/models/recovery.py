from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, RecoveryMode, RecoveryStatus, RestoreTarget
from apps.configs.managers.recovery import RecoveryPlanManager, RestoreJobManager, RestoreVerificationManager
from apps.configs.models.backup import BackupJob


class RecoveryPlan(models.Model):
    name = models.CharField(max_length=128, unique=True, db_index=True)
    mode = models.CharField(max_length=16, choices=RecoveryMode.choices(), db_index=True)
    target_tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    preferred_backup_type = models.CharField(max_length=16, blank=True, default="", db_index=True)
    target = models.CharField(max_length=16, choices=RestoreTarget.choices(), default=RestoreTarget.STAGING.value)
    rto_minutes = models.PositiveIntegerField(null=True, blank=True)
    rpo_minutes = models.PositiveIntegerField(null=True, blank=True)
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_default = models.BooleanField(default=False, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    priority = models.IntegerField(default=100, db_index=True)
    pre_checks = models.JSONField(default=list, blank=True)
    post_checks = models.JSONField(default=list, blank=True)
    runbook_steps = models.JSONField(default=list, blank=True)
    last_drilled_at = models.DateTimeField(null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RecoveryPlanManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_recovery_plan"
        verbose_name = "Recovery Plan"
        verbose_name_plural = "Recovery Plans"
        ordering = ("-is_primary", "-is_default", "priority", "name", "id")
        constraints = [models.UniqueConstraint(fields=["name"], condition=models.Q(is_deleted=False), name="configs_unique_active_recovery_name")]
        indexes = [models.Index(fields=["mode", "is_enabled"]), models.Index(fields=["target_tenant_id", "mode"]), models.Index(fields=["is_default", "mode"]), models.Index(fields=["last_drilled_at"])]

    def __str__(self) -> str:
        return f"{self.name} ({self.mode})"

    def is_global(self) -> bool:
        return not self.target_tenant_id

    def requires_drill(self) -> bool:
        if self.last_drilled_at is None:
            return True
        from apps.configs.utils import now

        delta = now() - self.last_drilled_at
        return delta.days >= ConfigDefaults.DR_DRILL_MAX_AGE_DAYS


class RestoreJob(models.Model):
    plan = models.ForeignKey(RecoveryPlan, on_delete=models.PROTECT, related_name="restore_jobs", null=True, blank=True)
    mode = models.CharField(max_length=16, choices=RecoveryMode.choices(), db_index=True)
    status = models.CharField(max_length=16, choices=RecoveryStatus.choices(), default=RecoveryStatus.PLANNED.value, db_index=True)
    source_backup = models.ForeignKey(BackupJob, on_delete=models.PROTECT, related_name="restore_jobs", null=True, blank=True)
    target_tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    target = models.CharField(max_length=16, choices=RestoreTarget.choices(), default=RestoreTarget.STAGING.value)
    target_time = models.DateTimeField(null=True, blank=True, db_index=True)
    target_database = models.CharField(max_length=128, blank=True, default="")
    preflight_started_at = models.DateTimeField(null=True, blank=True)
    verification_started_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    promoted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    timeout_at = models.DateTimeField(null=True, blank=True, db_index=True)
    error_message = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    created_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RestoreJobManager()

    class Meta:
        db_table = "configs_restore_job"
        verbose_name = "Restore Job"
        verbose_name_plural = "Restore Jobs"
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=["mode", "status"]), models.Index(fields=["target_tenant_id", "status"]), models.Index(fields=["source_backup", "status"]), models.Index(fields=["target", "status"]), models.Index(fields=["promoted_at"])]

    def __str__(self) -> str:
        return f"restore#{self.id} ({self.mode}/{self.status})"

    def is_terminal(self) -> bool:
        return self.status in (RecoveryStatus.SUCCEEDED.value, RecoveryStatus.FAILED.value, RecoveryStatus.ROLLED_BACK.value, RecoveryStatus.CANCELLED.value)

    def is_in_flight(self) -> bool:
        return self.status in (RecoveryStatus.PLANNED.value, RecoveryStatus.PREFLIGHT.value, RecoveryStatus.RUNNING.value, RecoveryStatus.VERIFYING.value)

    def is_promoted(self) -> bool:
        return self.promoted_at is not None


class RestoreVerification(models.Model):
    restore_job = models.ForeignKey(RestoreJob, on_delete=models.CASCADE, related_name="verifications")
    check_name = models.CharField(max_length=128)
    check_type = models.CharField(max_length=64, db_index=True)
    sequence = models.PositiveIntegerField(default=1)
    passed = models.BooleanField(default=False, db_index=True)
    duration_ms = models.PositiveIntegerField(null=True, blank=True)
    detail = models.TextField(blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RestoreVerificationManager()

    class Meta:
        db_table = "configs_restore_verification"
        verbose_name = "Restore Verification"
        verbose_name_plural = "Restore Verifications"
        ordering = ("restore_job_id", "sequence", "id")
        constraints = [models.UniqueConstraint(fields=["restore_job", "check_name"], name="configs_unique_restore_verification_check")]
        indexes = [models.Index(fields=["restore_job", "passed"]), models.Index(fields=["check_type", "passed"])]

    def __str__(self) -> str:
        return f"{self.restore_job_id}:{self.check_name}={'ok' if self.passed else 'fail'}"