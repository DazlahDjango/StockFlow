# apps/reporting/models/saved_report.py
from django.conf import settings
from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.reporting.constants import (
    REPORT_CATEGORY_MAX_LENGTH,
    REPORT_KEY_MAX_LENGTH,
    SAVED_REPORT_DESCRIPTION_MAX_LENGTH,
    SAVED_REPORT_NAME_MAX_LENGTH,
    SAVED_REPORT_VISIBILITY_CHOICES,
    SAVED_REPORT_VISIBILITY_PRIVATE,
)
from apps.reporting.managers.saved_report import SavedReportDefinitionTenantManager
from apps.reporting.validators import (
    validate_report_description,
    validate_report_key,
    validate_saved_report_name,
    validate_saved_report_visibility,
)


class SavedReportDefinition(TenantScopedModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+", db_index=True)
    report_key = models.CharField(max_length=REPORT_KEY_MAX_LENGTH, db_index=True, validators=[validate_report_key])
    name = models.CharField(max_length=SAVED_REPORT_NAME_MAX_LENGTH, validators=[validate_saved_report_name])
    description = models.TextField(max_length=SAVED_REPORT_DESCRIPTION_MAX_LENGTH, blank=True, default="", validators=[validate_report_description])
    category = models.CharField(max_length=REPORT_CATEGORY_MAX_LENGTH, blank=True, default="", db_index=True)
    visibility = models.CharField(max_length=16, choices=SAVED_REPORT_VISIBILITY_CHOICES, default=SAVED_REPORT_VISIBILITY_PRIVATE, db_index=True, validators=[validate_saved_report_visibility])
    shared_with_roles = models.JSONField(null=True, blank=True)
    parameters = models.JSONField(null=True, blank=True)
    filters = models.JSONField(null=True, blank=True)
    is_default = models.BooleanField(default=False, db_index=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    run_count = models.PositiveIntegerField(default=0)
    metadata = models.JSONField(null=True, blank=True)

    objects = SavedReportDefinitionTenantManager()

    class Meta:
        verbose_name = "Saved Report Definition"
        verbose_name_plural = "Saved Report Definitions"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["tenant", "owner"]),
            models.Index(fields=["tenant", "report_key"]),
            models.Index(fields=["tenant", "category"]),
            models.Index(fields=["tenant", "visibility"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "owner", "report_key", "name"],
                condition=models.Q(is_deleted=False),
                name="uniq_saved_report_definition_per_tenant_owner_report_name",
            ),
            models.CheckConstraint(condition=models.Q(run_count__gte=0), name="saved_report_definition_run_count_gte_0"),
        ]

    def __str__(self):
        return f"{self.report_key}:{self.name}"

    def record_run(self):
        from django.utils import timezone
        self.last_run_at = timezone.now()
        self.run_count = (self.run_count or 0) + 1
        self.save(update_fields=["last_run_at", "run_count", "updated_at"])