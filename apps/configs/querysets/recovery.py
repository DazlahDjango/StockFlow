from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import RecoveryMode, RecoveryStatus
from apps.configs.querysets.base import SoftDeleteQuerySet, TimestampedQuerySet


class RecoveryPlanQuerySet(SoftDeleteQuerySet):
    def enabled(self) -> "RecoveryPlanQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "RecoveryPlanQuerySet":
        return self.filter(is_enabled=False)

    def by_name(self, name: str) -> "RecoveryPlanQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_mode(self, mode: str) -> "RecoveryPlanQuerySet":
        return self.filter(mode=mode)

    def full_system(self) -> "RecoveryPlanQuerySet":
        return self.by_mode(RecoveryMode.FULL_SYSTEM.value)

    def pitr(self) -> "RecoveryPlanQuerySet":
        return self.by_mode(RecoveryMode.PITR.value)

    def tenant(self) -> "RecoveryPlanQuerySet":
        return self.by_mode(RecoveryMode.TENANT.value)

    def config(self) -> "RecoveryPlanQuerySet":
        return self.by_mode(RecoveryMode.CONFIG.value)

    def staging(self) -> "RecoveryPlanQuerySet":
        return self.by_mode(RecoveryMode.STAGING.value)

    def for_tenant(self, tenant_id: str) -> "RecoveryPlanQuerySet":
        if not tenant_id:
            return self.none()
        return self.filter(target_tenant_id=tenant_id)

    def global_scope(self) -> "RecoveryPlanQuerySet":
        return self.filter(target_tenant_id__isnull=True)

    def default(self) -> "RecoveryPlanQuerySet":
        return self.filter(is_default=True)

    def primary(self) -> "RecoveryPlanQuerySet":
        return self.filter(is_primary=True)

    def ordered_by_priority(self) -> "RecoveryPlanQuerySet":
        return self.order_by("-is_primary", "-is_default", "priority", "name", "id")

    def last_drilled_before(self, moment: Any) -> "RecoveryPlanQuerySet":
        return self.filter(last_drilled_at__lt=moment) | self.filter(last_drilled_at__isnull=True)

    def needs_drill(self, moment: Any = None) -> "RecoveryPlanQuerySet":
        from apps.configs.utils import compute_retention_cutoff
        from apps.configs.constants import ConfigDefaults

        cutoff = compute_retention_cutoff(unit="day", amount=ConfigDefaults.DR_DRILL_MAX_AGE_DAYS) if moment is None else moment
        return self.enabled().filter(last_drilled_at__isnull=True) | self.enabled().filter(last_drilled_at__lt=cutoff)

    def with_rto_rpo(self) -> "RecoveryPlanQuerySet":
        return self.exclude(rto_minutes__isnull=True).exclude(rpo_minutes__isnull=True)


class RestoreJobQuerySet(TimestampedQuerySet):
    def planned(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.PLANNED.value)

    def preflight(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.PREFLIGHT.value)

    def running(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.RUNNING.value)

    def verifying(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.VERIFYING.value)

    def succeeded(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.SUCCEEDED.value)

    def failed(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.FAILED.value)

    def rolled_back(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.ROLLED_BACK.value)

    def cancelled(self) -> "RestoreJobQuerySet":
        return self.filter(status=RecoveryStatus.CANCELLED.value)

    def terminal(self) -> "RestoreJobQuerySet":
        return self.filter(status__in=(RecoveryStatus.SUCCEEDED.value, RecoveryStatus.FAILED.value, RecoveryStatus.ROLLED_BACK.value, RecoveryStatus.CANCELLED.value))

    def in_flight(self) -> "RestoreJobQuerySet":
        return self.filter(status__in=(RecoveryStatus.PLANNED.value, RecoveryStatus.PREFLIGHT.value, RecoveryStatus.RUNNING.value, RecoveryStatus.VERIFYING.value))

    def by_plan(self, plan_id: int) -> "RestoreJobQuerySet":
        return self.filter(plan_id=plan_id)

    def by_mode(self, mode: str) -> "RestoreJobQuerySet":
        return self.filter(mode=mode)

    def by_source_backup(self, backup_id: int) -> "RestoreJobQuerySet":
        return self.filter(source_backup_id=backup_id)

    def by_target_tenant(self, tenant_id: str) -> "RestoreJobQuerySet":
        if not tenant_id:
            return self.none()
        return self.filter(target_tenant_id=tenant_id)

    def by_target(self, target: str) -> "RestoreJobQuerySet":
        return self.filter(target=target)

    def production_target(self) -> "RestoreJobQuerySet":
        return self.by_target("production")

    def staging_target(self) -> "RestoreJobQuerySet":
        return self.by_target("staging")

    def scratch_target(self) -> "RestoreJobQuerySet":
        return self.by_target("scratch")

    def promoted(self) -> "RestoreJobQuerySet":
        return self.filter(promoted_at__isnull=False)

    def not_promoted(self) -> "RestoreJobQuerySet":
        return self.filter(promoted_at__isnull=True)

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_succeeded(self) -> Any:
        return self.succeeded().order_by("-completed_at", "-id").first()

    def overdue(self, moment: Any = None) -> "RestoreJobQuerySet":
        reference = moment or timezone.now()
        return self.in_flight().filter(timeout_at__isnull=False, timeout_at__lt=reference)

    def started_since(self, moment: Any) -> "RestoreJobQuerySet":
        return self.filter(started_at__gte=moment)

    def completed_since(self, moment: Any) -> "RestoreJobQuerySet":
        return self.filter(completed_at__gte=moment)

    def for_pitr(self) -> "RestoreJobQuerySet":
        return self.by_mode(RecoveryMode.PITR.value).filter(target_time__isnull=False)

    def ordered_newest(self) -> "RestoreJobQuerySet":
        return self.order_by("-created_at", "-id")


class RestoreVerificationQuerySet(TimestampedQuerySet):
    def by_restore_job(self, restore_job_id: int) -> "RestoreVerificationQuerySet":
        return self.filter(restore_job_id=restore_job_id)

    def passed(self) -> "RestoreVerificationQuerySet":
        return self.filter(passed=True)

    def failed(self) -> "RestoreVerificationQuerySet":
        return self.filter(passed=False)

    def by_check_name(self, check_name: str) -> "RestoreVerificationQuerySet":
        if not check_name:
            return self.none()
        return self.filter(check_name=check_name)

    def by_check_type(self, check_type: str) -> "RestoreVerificationQuerySet":
        return self.filter(check_type=check_type)

    def latest_for_job(self, restore_job_id: int) -> Any:
        return self.by_restore_job(restore_job_id).order_by("-created_at", "-id").first()

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def failed_since(self, moment: Any) -> "RestoreVerificationQuerySet":
        return self.failed().filter(created_at__gte=moment)

    def ordered_by_sequence(self) -> "RestoreVerificationQuerySet":
        return self.order_by("sequence", "id")

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(created_at__lt=cutoff).delete()[0]