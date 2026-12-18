from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, RiskCategory, RiskSeverity, RiskStatus
from apps.configs.managers.risk import MitigationActionManager, RiskAssessmentManager, RiskManager, RiskSignalManager
from apps.configs.validators import validate_risk_scoring


class Risk(models.Model):
    category = models.CharField(max_length=32, choices=RiskCategory.choices(), db_index=True)
    signal_type = models.CharField(max_length=64, blank=True, default="", db_index=True)
    title = models.CharField(max_length=ConfigDefaults.RISK_TITLE_MAX_LENGTH)
    description = models.TextField(max_length=ConfigDefaults.RISK_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    likelihood = models.PositiveSmallIntegerField(default=1)
    impact = models.PositiveSmallIntegerField(default=1)
    score = models.PositiveIntegerField(default=1, db_index=True)
    severity = models.CharField(max_length=16, choices=RiskSeverity.choices(), default=RiskSeverity.LOW.value, db_index=True)
    status = models.CharField(max_length=16, choices=RiskStatus.choices(), default=RiskStatus.OPEN.value, db_index=True)
    owner_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    is_auto_generated = models.BooleanField(default=False, db_index=True)
    mitigation_notes = models.TextField(blank=True, default="")
    review_at = models.DateTimeField(null=True, blank=True, db_index=True)
    mitigated_at = models.DateTimeField(null=True, blank=True, db_index=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    closure_reason = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RiskManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_risk"
        verbose_name = "Risk"
        verbose_name_plural = "Risks"
        ordering = ("-score", "-created_at", "-id")
        indexes = [models.Index(fields=["category", "status"]), models.Index(fields=["severity", "status"]), models.Index(fields=["signal_type", "status"]), models.Index(fields=["status", "review_at"]), models.Index(fields=["is_auto_generated", "signal_type"])]

    def __str__(self) -> str:
        return f"[{self.severity}] {self.title}"

    def clean(self) -> None:
        validate_risk_scoring(self.likelihood, self.impact)

    def is_active(self) -> bool:
        return self.status in (RiskStatus.OPEN.value, RiskStatus.MITIGATING.value)

    def is_resolved(self) -> bool:
        return self.status in (RiskStatus.MITIGATED.value, RiskStatus.ACCEPTED.value, RiskStatus.CLOSED.value)

    def recompute_score(self) -> None:
        from apps.configs.utils import classify_risk_severity

        self.score = int(self.likelihood) * int(self.impact)
        self.severity = classify_risk_severity(self.score)


class RiskSignal(models.Model):
    signal_type = models.CharField(max_length=64, db_index=True)
    risk = models.ForeignKey(Risk, on_delete=models.SET_NULL, null=True, blank=True, related_name="signals")
    severity = models.CharField(max_length=16, choices=RiskSeverity.choices(), default=RiskSeverity.LOW.value, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)
    raised_at = models.DateTimeField(db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True, db_index=True)
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RiskSignalManager()

    class Meta:
        db_table = "configs_risk_signal"
        verbose_name = "Risk Signal"
        verbose_name_plural = "Risk Signals"
        ordering = ("-raised_at", "-id")
        indexes = [models.Index(fields=["signal_type", "is_active"]), models.Index(fields=["risk", "is_active"]), models.Index(fields=["severity", "is_active"]), models.Index(fields=["raised_at"])]

    def __str__(self) -> str:
        return f"{self.signal_type} ({'active' if self.is_active else 'resolved'})"


class RiskAssessment(models.Model):
    trigger = models.CharField(max_length=16, default="scheduled", db_index=True)
    status = models.CharField(max_length=16, default="running", db_index=True)
    overall_severity = models.CharField(max_length=16, choices=RiskSeverity.choices(), blank=True, default="", db_index=True)
    open_risk_count = models.PositiveIntegerField(default=0)
    posture_changed = models.BooleanField(default=False, db_index=True)
    assessed_at = models.DateTimeField(db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    error_message = models.TextField(blank=True, default="")
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = RiskAssessmentManager()

    class Meta:
        db_table = "configs_risk_assessment"
        verbose_name = "Risk Assessment"
        verbose_name_plural = "Risk Assessments"
        ordering = ("-assessed_at", "-id")
        indexes = [models.Index(fields=["status", "assessed_at"]), models.Index(fields=["overall_severity", "assessed_at"]), models.Index(fields=["posture_changed"])]

    def __str__(self) -> str:
        return f"assessment#{self.id} ({self.status}/{self.overall_severity})"

    def is_completed(self) -> bool:
        return self.status == "completed"


class MitigationAction(models.Model):
    risk = models.ForeignKey(Risk, on_delete=models.CASCADE, related_name="mitigations")
    title = models.CharField(max_length=255)
    status = models.CharField(max_length=16, default="open", db_index=True)
    owner_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    due_at = models.DateTimeField(null=True, blank=True, db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True, db_index=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    outcome = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = MitigationActionManager()

    class Meta:
        db_table = "configs_mitigation_action"
        verbose_name = "Mitigation Action"
        verbose_name_plural = "Mitigation Actions"
        ordering = ("due_at", "created_at", "id")
        indexes = [models.Index(fields=["risk", "status"]), models.Index(fields=["status", "due_at"]), models.Index(fields=["owner_id", "status"])]

    def __str__(self) -> str:
        return f"{self.title} ({self.status})"

    def is_active(self) -> bool:
        return self.status in ("open", "in_progress")

    def is_overdue(self) -> bool:
        if not self.is_active() or self.due_at is None:
            return False
        from apps.configs.utils import now

        return self.due_at < now()