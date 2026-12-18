from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, JobPriority, JobStatus, JobType
from apps.configs.managers.jobs import PlatformJobManager


class PlatformJob(models.Model):
    job_type = models.CharField(max_length=32, choices=JobType.choices(), db_index=True)
    status = models.CharField(max_length=16, choices=JobStatus.choices(), default=JobStatus.QUEUED.value, db_index=True)
    priority = models.CharField(max_length=16, choices=JobPriority.choices(), default=JobPriority.NORMAL.value, db_index=True)
    priority_rank = models.PositiveSmallIntegerField(default=2, db_index=True)
    queue_name = models.CharField(max_length=64, blank=True, default="", db_index=True)
    worker_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    parent_job = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True, related_name="child_jobs")
    target_type = models.CharField(max_length=64, blank=True, default="", db_index=True)
    target_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    module_id = models.IntegerField(null=True, blank=True, db_index=True)
    idempotency_key = models.CharField(max_length=128, blank=True, default="", db_index=True)
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    retry_count = models.PositiveSmallIntegerField(default=0)
    progress_percent = models.PositiveSmallIntegerField(null=True, blank=True)
    scheduled_at = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    heartbeat_at = models.DateTimeField(null=True, blank=True, db_index=True)
    next_retry_at = models.DateTimeField(null=True, blank=True, db_index=True)
    timeout_at = models.DateTimeField(null=True, blank=True, db_index=True)
    result_json = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, default="")
    parameters = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_by = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PlatformJobManager()

    class Meta:
        db_table = "configs_platform_job"
        verbose_name = "Platform Job"
        verbose_name_plural = "Platform Jobs"
        ordering = ("-created_at", "-id")
        constraints = [models.UniqueConstraint(fields=["idempotency_key"], condition=~models.Q(idempotency_key=""), name="configs_unique_job_idempotency")]
        indexes = [models.Index(fields=["job_type", "status"]), models.Index(fields=["status", "priority_rank", "scheduled_at"]), models.Index(fields=["parent_job", "status"]), models.Index(fields=["target_type", "target_id"]), models.Index(fields=["worker_id", "status"]), models.Index(fields=["next_retry_at", "status"]), models.Index(fields=["timeout_at", "status"]), models.Index(fields=["correlation_id"])]

    def __str__(self) -> str:
        return f"{self.job_type}#{self.id} ({self.status})"

    def is_terminal(self) -> bool:
        return self.status in (JobStatus.SUCCEEDED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value, JobStatus.DEAD_LETTER.value, JobStatus.TIMED_OUT.value)

    def is_in_flight(self) -> bool:
        return self.status in (JobStatus.QUEUED.value, JobStatus.RUNNING.value, JobStatus.RETRYING.value)

    def is_retryable(self) -> bool:
        return self.status in (JobStatus.FAILED.value, JobStatus.TIMED_OUT.value)