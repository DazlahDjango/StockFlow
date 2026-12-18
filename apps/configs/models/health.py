from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, HealthStatus, ProbeIntervalSeconds, ProbeType
from apps.configs.managers.health import HealthCheckResultManager, HealthProbeDefinitionManager
from apps.configs.validators import validate_interval_seconds
from apps.configs.models.registry import RegisteredModule


class HealthProbeDefinition(models.Model):
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="probes")
    probe_type = models.CharField(max_length=16, choices=ProbeType.choices(), default=ProbeType.READINESS.value, db_index=True)
    probe_path = models.CharField(max_length=255)
    interval_seconds = models.PositiveIntegerField(default=ProbeIntervalSeconds.NORMAL.value)
    timeout_seconds = models.PositiveIntegerField(default=30)
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_public_safe = models.BooleanField(default=False)
    next_run_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = HealthProbeDefinitionManager()

    class Meta:
        db_table = "configs_health_probe_definition"
        verbose_name = "Health Probe Definition"
        verbose_name_plural = "Health Probe Definitions"
        ordering = ("module_id", "probe_type", "id")
        constraints = [models.UniqueConstraint(fields=["module", "probe_type"], name="configs_unique_module_probe")]
        indexes = [models.Index(fields=["is_enabled", "next_run_at"]), models.Index(fields=["module", "probe_type"])]

    def __str__(self) -> str:
        return f"{self.module.app_label}:{self.probe_type}"

    def clean(self) -> None:
        validate_interval_seconds(self.interval_seconds)
        if self.timeout_seconds < 1:
            raise models.ValidationError("timeout_seconds must be positive.")

    def is_due(self, moment=None) -> bool:
        if self.next_run_at is None:
            return self.is_enabled
        from django.utils import timezone

        reference = moment or timezone.now()
        return self.is_enabled and self.next_run_at <= reference


class HealthCheckResult(models.Model):
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="health_results")
    probe_type = models.CharField(max_length=16, choices=ProbeType.choices(), default=ProbeType.READINESS.value, db_index=True)
    status = models.CharField(max_length=16, choices=HealthStatus.choices(), default=HealthStatus.UNKNOWN.value, db_index=True)
    previous_status = models.CharField(max_length=16, choices=HealthStatus.choices(), blank=True, default="")
    state_changed = models.BooleanField(default=False, db_index=True)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    detail = models.CharField(max_length=ConfigDefaults.HEALTH_PROBE_DETAIL_MAX_LENGTH, blank=True, default="")
    error_message = models.TextField(blank=True, default="")
    checked_at = models.DateTimeField(db_index=True)
    checked_by = models.CharField(max_length=64, blank=True, default="")
    correlation_id = models.CharField(max_length=ConfigDefaults.AUDIT_CORRELATION_ID_MAX_LENGTH, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = HealthCheckResultManager()

    class Meta:
        db_table = "configs_health_check_result"
        verbose_name = "Health Check Result"
        verbose_name_plural = "Health Check Results"
        ordering = ("-checked_at", "-id")
        indexes = [models.Index(fields=["module", "probe_type", "checked_at"]), models.Index(fields=["status", "checked_at"]), models.Index(fields=["state_changed", "checked_at"]), models.Index(fields=["correlation_id"])]

    def __str__(self) -> str:
        return f"{self.module.app_label}:{self.probe_type}={self.status}"

    def is_healthy(self) -> bool:
        return self.status == HealthStatus.HEALTHY.value

    def is_failed(self) -> bool:
        return self.status in (HealthStatus.DEGRADED.value, HealthStatus.UNHEALTHY.value)