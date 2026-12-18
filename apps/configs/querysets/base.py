from __future__ import annotations

from typing import Any

from django.apps import apps
from django.db import models
from django.db.models import F, Q, QuerySet
from django.utils import timezone

from apps.configs.constants import ConfigDefaults, JobStatus


_STANDALONE_MANAGER_MODELS = {
    "BackupChainLinkManager": "BackupChainLink",
    "BackupJobManager": "BackupJob",
    "BackupManifestManager": "BackupManifest",
    "DatabaseInspectionSnapshotManager": "DatabaseInspectionSnapshot",
    "DatabaseOperationManager": "DatabaseOperation",
    "EncryptionKeyManager": "EncryptionKey",
    "FeatureFlagManager": "FeatureFlag",
    "HealthCheckResultManager": "HealthCheckResult",
    "HealthProbeDefinitionManager": "HealthProbeDefinition",
    "KeyProviderConfigManager": "KeyProviderConfig",
    "KeyRotationManager": "KeyRotation",
    "KeyVersionManager": "KeyVersion",
    "MaintenanceOperationManager": "MaintenanceOperation",
    "MaintenanceWindowManager": "MaintenanceWindow",
    "MitigationActionManager": "MitigationAction",
    "ModuleDependencyManager": "ModuleDependency",
    "PlatformAuditEventManager": "PlatformAuditEvent",
    "PlatformJobManager": "PlatformJob",
    "PlatformLockManager": "PlatformLock",
    "PlatformSettingManager": "PlatformSetting",
    "RecoveryPlanManager": "RecoveryPlan",
    "RegisteredModuleManager": "RegisteredModule",
    "RetentionPolicyManager": "RetentionPolicy",
    "RetentionRunManager": "RetentionRun",
    "RestoreJobManager": "RestoreJob",
    "RestoreVerificationManager": "RestoreVerification",
    "RiskAssessmentManager": "RiskAssessment",
    "RiskManager": "Risk",
    "RiskSignalManager": "RiskSignal",
    "SettingDefinitionManager": "SettingDefinition",
    "StorageBackendHealthManager": "StorageBackendHealth",
    "StorageBackendManager": "StorageBackend",
}


class PlatformQuerySet(QuerySet):
    def active(self) -> "PlatformQuerySet":
        return self.filter(is_active=True)

    def inactive(self) -> "PlatformQuerySet":
        return self.filter(is_active=False)

    def newest_first(self) -> "PlatformQuerySet":
        return self.order_by("-created_at", "-id")

    def oldest_first(self) -> "PlatformQuerySet":
        return self.order_by("created_at", "id")

    def created_between(self, start: Any, end: Any) -> "PlatformQuerySet":
        return self.filter(created_at__gte=start, created_at__lte=end)

    def created_since(self, moment: Any) -> "PlatformQuerySet":
        return self.filter(created_at__gte=moment)

    def created_before(self, moment: Any) -> "PlatformQuerySet":
        return self.filter(created_at__lt=moment)

    def updated_since(self, moment: Any) -> "PlatformQuerySet":
        return self.filter(updated_at__gte=moment)

    def by_ids(self, ids: list[Any]) -> "PlatformQuerySet":
        if not ids:
            return self.none()
        return self.filter(id__in=ids)

    def by_uuid(self, value: str) -> "PlatformQuerySet":
        if not value:
            return self.none()
        return self.filter(uuid=value)

    def exclude_ids(self, ids: list[Any]) -> "PlatformQuerySet":
        if not ids:
            return self
        return self.exclude(id__in=ids)

    def limit(self, count: int) -> "PlatformQuerySet":
        if count is None or count < 1:
            return self.none()
        return self[:count]


class SoftDeleteQuerySet(PlatformQuerySet):
    def alive(self) -> "SoftDeleteQuerySet":
        return self.filter(is_deleted=False)

    def deleted(self) -> "SoftDeleteQuerySet":
        return self.filter(is_deleted=True)

    def soft_delete(self) -> int:
        return self.alive().update(is_deleted=True, deleted_at=timezone.now())

    def restore(self) -> int:
        return self.deleted().update(is_deleted=False, deleted_at=None)


class TimestampedQuerySet(PlatformQuerySet):
    def stale(self, *, older_than_seconds: int) -> "TimestampedQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.filter(updated_at__lt=cutoff)

    def fresh(self, *, newer_than_seconds: int) -> "TimestampedQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=newer_than_seconds)
        return self.filter(updated_at__gte=cutoff)


class JobQuerySet(TimestampedQuerySet):
    def queued(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.QUEUED.value)

    def running(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.RUNNING.value)

    def retrying(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.RETRYING.value)

    def failed(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.FAILED.value)

    def succeeded(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.SUCCEEDED.value)

    def cancelled(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.CANCELLED.value)

    def dead_letter(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.DEAD_LETTER.value)

    def timed_out(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.TIMED_OUT.value)

    def terminal(self) -> "JobQuerySet":
        return self.filter(status__in=(JobStatus.SUCCEEDED.value, JobStatus.FAILED.value, JobStatus.CANCELLED.value, JobStatus.DEAD_LETTER.value, JobStatus.TIMED_OUT.value))

    def in_flight(self) -> "JobQuerySet":
        return self.filter(status__in=(JobStatus.QUEUED.value, JobStatus.RUNNING.value, JobStatus.RETRYING.value))

    def by_type(self, job_type: str) -> "JobQuerySet":
        return self.filter(job_type=job_type)

    def by_priority(self, priority: str) -> "JobQuerySet":
        return self.filter(priority=priority)

    def due_for_retry(self, moment: Any = None) -> "JobQuerySet":
        reference = moment or timezone.now()
        return self.filter(status=JobStatus.RETRYING.value, next_retry_at__lte=reference, next_retry_at__isnull=False)

    def overdue(self, moment: Any = None) -> "JobQuerySet":
        reference = moment or timezone.now()
        return self.running().filter(timeout_at__isnull=False, timeout_at__lt=reference)

    def scheduled(self) -> "JobQuerySet":
        return self.filter(status=JobStatus.QUEUED.value, scheduled_at__isnull=False)

    def due(self, moment: Any = None) -> "JobQuerySet":
        reference = moment or timezone.now()
        return self.queued().filter(Q(scheduled_at__isnull=True) | Q(scheduled_at__lte=reference))

    def for_correlation(self, correlation_id: str) -> "JobQuerySet":
        if not correlation_id:
            return self.none()
        return self.filter(correlation_id=correlation_id)

    def for_actor(self, actor_id: str) -> "JobQuerySet":
        if not actor_id:
            return self.none()
        return self.filter(created_by=actor_id)

    def high_priority_first(self) -> "JobQuerySet":
        return self.order_by("-priority_rank", F("scheduled_at").asc(nulls_first=True), "created_at")

    def oldest_unfinished(self) -> "JobQuerySet":
        return self.in_flight().order_by("created_at", "id")

    def with_stale_heartbeat(self, *, threshold_seconds: int = 300) -> "JobQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=threshold_seconds)
        return self.running().filter(heartbeat_at__isnull=False, heartbeat_at__lt=cutoff)

    def prune_terminal_before(self, cutoff: Any) -> int:
        return self.terminal().filter(created_at__lt=cutoff).delete()[0]


class AppendOnlyQuerySet(TimestampedQuerySet):
    def update(self, **kwargs: Any) -> int:
        raise PermissionError("Append-only queryset does not permit update.")

    def delete(self) -> tuple[int, dict[str, int]]:
        raise PermissionError("Append-only queryset does not permit delete.")

    def bulk_update(self, objs: Any, fields: Any, batch_size: int | None = None) -> int:
        raise PermissionError("Append-only queryset does not permit bulk_update.")

    def bulk_create(self, objs: Any, *args: Any, **kwargs: Any) -> Any:
        raise PermissionError("Append-only queryset does not permit bulk_create.")

    def latest_event(self) -> Any:
        return self.order_by("-sequence", "-id").first()

    def by_sequence_range(self, start: int, end: int) -> "AppendOnlyQuerySet":
        return self.filter(sequence__gte=start, sequence__lte=end)

    def by_actor(self, actor_id: str) -> "AppendOnlyQuerySet":
        if not actor_id:
            return self.none()
        return self.filter(actor_id=actor_id)

    def by_action(self, action: str) -> "AppendOnlyQuerySet":
        if not action:
            return self.none()
        return self.filter(action=action)

    def by_actions(self, actions: list[str]) -> "AppendOnlyQuerySet":
        if not actions:
            return self.none()
        return self.filter(action__in=actions)

    def by_target(self, target_type: str, target_id: str) -> "AppendOnlyQuerySet":
        return self.filter(target_type=target_type, target_id=str(target_id))

    def by_outcome(self, outcome: str) -> "AppendOnlyQuerySet":
        return self.filter(outcome=outcome)

    def by_severity(self, severity: str) -> "AppendOnlyQuerySet":
        return self.filter(severity=severity)

    def critical(self) -> "AppendOnlyQuerySet":
        return self.filter(severity__in=("critical",))

    def for_correlation(self, correlation_id: str) -> "AppendOnlyQuerySet":
        if not correlation_id:
            return self.none()
        return self.filter(correlation_id=correlation_id)

    def occurred_between(self, start: Any, end: Any) -> "AppendOnlyQuerySet":
        return self.filter(occurred_at__gte=start, occurred_at__lte=end)

    def occurred_since(self, moment: Any) -> "AppendOnlyQuerySet":
        return self.filter(occurred_at__gte=moment)

    def occurred_before(self, moment: Any) -> "AppendOnlyQuerySet":
        return self.filter(occurred_at__lt=moment)

    def ordered_chain(self) -> "AppendOnlyQuerySet":
        return self.order_by("sequence", "id")


class PlatformManagerBase(models.Manager):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if self.model is None and apps.ready:
            model_name = _STANDALONE_MANAGER_MODELS.get(type(self).__name__)
            if model_name is not None:
                self.model = apps.get_model("configs", model_name)

    def get_queryset(self) -> PlatformQuerySet:
        return PlatformQuerySet(self.model, using=self._db)

    def active(self) -> PlatformQuerySet:
        return self.get_queryset().active()

    def newest_first(self) -> PlatformQuerySet:
        return self.get_queryset().newest_first()


class SoftDeleteManagerBase(PlatformManagerBase):
    def get_queryset(self) -> SoftDeleteQuerySet:
        return SoftDeleteQuerySet(self.model, using=self._db)

    def alive(self) -> SoftDeleteQuerySet:
        return self.get_queryset().alive()

    def deleted(self) -> SoftDeleteQuerySet:
        return self.get_queryset().deleted()


class AppendOnlyManagerBase(PlatformManagerBase):
    def get_queryset(self) -> AppendOnlyQuerySet:
        return AppendOnlyQuerySet(self.model, using=self._db)

    def latest_event(self) -> Any:
        return self.get_queryset().latest_event()

    def ordered_chain(self) -> AppendOnlyQuerySet:
        return self.get_queryset().ordered_chain()


def default_ordering() -> tuple[str, ...]:
    return ("-created_at", "-id")


def default_platform_meta() -> dict[str, Any]:
    return {"abstract": True, "ordering": default_ordering(), "get_latest_by": "created_at"}


def default_append_only_meta() -> dict[str, Any]:
    return {"abstract": True, "ordering": ("sequence", "id"), "get_latest_by": "sequence"}