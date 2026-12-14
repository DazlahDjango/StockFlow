# apps/reporting/models/report_run.py
from django.conf import settings
from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import REPORT_KEY_MAX_LENGTH
from apps.reporting.managers.base import TenantScopedReportManager
from apps.reporting.validators import validate_report_key


class ReportRun(TenantScopedModel):
    report_key = models.CharField(max_length=REPORT_KEY_MAX_LENGTH, db_index=True, validators=[validate_report_key])
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    warehouse = models.ForeignKey("warehouse.Warehouse", null=True, blank=True, on_delete=models.SET_NULL, related_name="+", db_index=True)
    scope_payload = models.JSONField(null=True, blank=True)
    parameters = models.JSONField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(default=0)
    row_count = models.PositiveIntegerField(default=0)
    succeeded = models.BooleanField(default=True, db_index=True)
    error_message = models.TextField(blank=True, default="")
    metadata = models.JSONField(null=True, blank=True)

    objects = TenantScopedReportManager()

    class Meta:
        verbose_name = "Report Run"
        verbose_name_plural = "Report Runs"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["tenant", "report_key", "created_at"]),
            models.Index(fields=["tenant", "actor", "created_at"]),
        ]
        constraints = [
            models.CheckConstraint(condition=models.Q(duration_ms__gte=0), name="report_run_duration_ms_gte_0"),
            models.CheckConstraint(condition=models.Q(row_count__gte=0), name="report_run_row_count_gte_0"),
        ]

    def __str__(self):
        return f"{self.report_key}:{self.succeeded}"