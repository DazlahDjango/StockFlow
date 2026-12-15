# apps/reporting/models/export_job.py
from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import (
    EXPORT_FORMAT_CHOICES,
    EXPORT_JOB_DEFAULT_RETENTION_DAYS,
    EXPORT_STATUS_CHOICES,
    EXPORT_STATUS_PENDING,
    REPORT_KEY_MAX_LENGTH,
)
from apps.reporting.managers.export_job import ReportExportJobTenantManager
from apps.reporting.validators import (
    validate_export_format,
    validate_export_retention_days,
    validate_export_row_count,
    validate_report_key,
)


class ReportExportJob(TenantScopedModel):
    report_key = models.CharField(max_length=REPORT_KEY_MAX_LENGTH, db_index=True, validators=[validate_report_key])
    report_name = models.CharField(max_length=128, blank=True, default="")
    format = models.CharField(max_length=8, choices=EXPORT_FORMAT_CHOICES, default="csv", db_index=True, validators=[validate_export_format])
    status = models.CharField(max_length=16, choices=EXPORT_STATUS_CHOICES, default=EXPORT_STATUS_PENDING, db_index=True)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    parameters = models.JSONField(null=True, blank=True)
    scope_payload = models.JSONField(null=True, blank=True)
    row_count = models.PositiveIntegerField(default=0, validators=[validate_export_row_count])
    file = models.FileField(upload_to="reporting/exports/%Y/%m/%d/", null=True, blank=True)
    file_name = models.CharField(max_length=255, blank=True, default="")
    file_size = models.BigIntegerField(null=True, blank=True)
    content_type = models.CharField(max_length=100, blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    retention_days = models.PositiveIntegerField(default=EXPORT_JOB_DEFAULT_RETENTION_DAYS, validators=[validate_export_retention_days])
    task_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    idempotency_key = models.CharField(max_length=128, blank=True, default="", db_index=True)
    metadata = models.JSONField(null=True, blank=True)

    objects = ReportExportJobTenantManager()

    class Meta:
        verbose_name = "Report Export Job"
        verbose_name_plural = "Report Export Jobs"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "report_key", "created_at"]),
            models.Index(fields=["tenant", "requested_by", "created_at"]),
            models.Index(fields=["tenant", "expires_at"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "idempotency_key"],
                condition=models.Q(is_deleted=False) & ~models.Q(idempotency_key=""),
                name="uniq_export_job_per_tenant_idempotency_key",
            ),
            models.CheckConstraint(condition=models.Q(row_count__gte=0), name="export_job_row_count_gte_0"),
            models.CheckConstraint(condition=models.Q(retention_days__gte=1), name="export_job_retention_days_gte_1"),
        ]

    def __str__(self):
        return f"{self.report_key}:{self.format}:{self.status}"

    def mark_running(self, task_id=None):
        self.status = "running"
        self.started_at = timezone.now()
        if task_id:
            self.task_id = task_id
        self.save(update_fields=["status", "started_at", "task_id", "updated_at"])

    def mark_completed(self, file_name="", file_size=None, content_type="", row_count=0):
        now = timezone.now()
        self.status = "completed"
        self.completed_at = now
        self.file_name = file_name
        if file_size is not None:
            self.file_size = file_size
        if content_type:
            self.content_type = content_type
        self.row_count = row_count
        if self.retention_days:
            self.expires_at = now + timezone.timedelta(days=self.retention_days)
        self.error_message = ""
        self.save(update_fields=["status", "completed_at", "file", "file_name", "file_size", "content_type", "row_count", "expires_at", "error_message", "updated_at"])

    def mark_failed(self, error_message=""):
        self.status = "failed"
        self.error_message = error_message
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "error_message", "completed_at", "updated_at"])

    def mark_cancelled(self):
        self.status = "cancelled"
        self.completed_at = timezone.now()
        self.save(update_fields=["status", "completed_at", "updated_at"])