from __future__ import annotations

from django.db import models

from apps.configs.constants import AuditOutcome, AuditSeverity, AuditSource, ConfigDefaults
from apps.configs.managers.audit import PlatformAuditEventManager
from apps.configs.utils import build_audit_hash


class PlatformAuditEvent(models.Model):
    sequence = models.PositiveBigIntegerField(db_index=True)
    actor_id = models.CharField(max_length=64, db_index=True)
    actor_type = models.CharField(max_length=16, default="user", db_index=True)
    action = models.CharField(max_length=128, db_index=True)
    outcome = models.CharField(max_length=16, choices=AuditOutcome.choices(), default=AuditOutcome.SUCCESS.value, db_index=True)
    severity = models.CharField(max_length=16, choices=AuditSeverity.choices(), default=AuditSeverity.INFO.value, db_index=True)
    source = models.CharField(max_length=16, choices=AuditSource.choices(), default=AuditSource.API.value, db_index=True)
    target_type = models.CharField(max_length=ConfigDefaults.AUDIT_TARGET_TYPE_MAX_LENGTH, blank=True, default="", db_index=True)
    target_id = models.CharField(max_length=ConfigDefaults.AUDIT_TARGET_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    ip = models.CharField(max_length=ConfigDefaults.AUDIT_IP_MAX_LENGTH, blank=True, default="")
    user_agent = models.CharField(max_length=ConfigDefaults.AUDIT_USER_AGENT_MAX_LENGTH, blank=True, default="")
    parameters = models.JSONField(default=dict, blank=True)
    previous_hash = models.CharField(max_length=64, blank=True, default="")
    event_hash = models.CharField(max_length=64, blank=True, default="", db_index=True)
    occurred_at = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PlatformAuditEventManager()

    class Meta:
        db_table = "configs_platform_audit_event"
        verbose_name = "Platform Audit Event"
        verbose_name_plural = "Platform Audit Events"
        ordering = ("sequence", "id")
        constraints = [models.UniqueConstraint(fields=["sequence"], name="configs_unique_audit_sequence")]
        indexes = [models.Index(fields=["actor_id", "occurred_at"]), models.Index(fields=["action", "occurred_at"]), models.Index(fields=["target_type", "target_id"]), models.Index(fields=["severity", "occurred_at"]), models.Index(fields=["outcome", "occurred_at"]), models.Index(fields=["correlation_id"]), models.Index(fields=["occurred_at"])]

    def __str__(self) -> str:
        return f"#{self.sequence} {self.action} by {self.actor_id}"

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionError("PlatformAuditEvent is append-only and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError("PlatformAuditEvent is append-only and cannot be deleted.")

    def recompute_hash(self) -> str:
        payload = {"actor_id": self.actor_id, "actor_type": self.actor_type, "action": self.action, "sequence": self.sequence, "previous_hash": self.previous_hash, "occurred_at": self.occurred_at, "parameters": self.parameters, "target_type": self.target_type, "target_id": self.target_id, "outcome": self.outcome, "severity": self.severity, "source": self.source, "correlation_id": self.correlation_id}
        return build_audit_hash(self.previous_hash, payload)