from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import RecoveryStatus
from apps.configs.managers.base import SoftDeleteDomainManagerBase, TimestampedManagerBase
from apps.configs.querysets.recovery import RecoveryPlanQuerySet, RestoreJobQuerySet, RestoreVerificationQuerySet


class RecoveryPlanManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> RecoveryPlanQuerySet:
        return RecoveryPlanQuerySet(self.model, using=self._db)

    def enabled(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().disabled()

    def by_name(self, name: str) -> RecoveryPlanQuerySet:
        return self.get_queryset().by_name(name)

    def by_mode(self, mode: str) -> RecoveryPlanQuerySet:
        return self.get_queryset().by_mode(mode)

    def full_system(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().full_system()

    def pitr(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().pitr()

    def tenant(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().tenant()

    def config(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().config()

    def staging(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().staging()

    def for_tenant(self, tenant_id: str) -> RecoveryPlanQuerySet:
        return self.get_queryset().for_tenant(tenant_id)

    def global_scope(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().global_scope()

    def default(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().default()

    def primary(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().primary()

    def ordered_by_priority(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().ordered_by_priority()

    def last_drilled_before(self, moment: Any) -> RecoveryPlanQuerySet:
        return self.get_queryset().last_drilled_before(moment)

    def needs_drill(self, moment: Any = None) -> RecoveryPlanQuerySet:
        return self.get_queryset().needs_drill(moment=moment)

    def with_rto_rpo(self) -> RecoveryPlanQuerySet:
        return self.get_queryset().with_rto_rpo()

    def get_by_name(self, name: str) -> Any:
        return self.alive().by_name(name).first()

    def resolve_default_for_mode(self, mode: str, tenant_id: str | None = None) -> Any:
        queryset = self.alive().by_mode(mode)
        if tenant_id is not None:
            tenant_specific = queryset.for_tenant(tenant_id).ordered_by_priority().first()
            if tenant_specific is not None:
                return tenant_specific
        default_plan = queryset.default().ordered_by_priority().first()
        if default_plan is not None:
            return default_plan
        return queryset.global_scope().ordered_by_priority().first()

    def set_default(self, plan_id: int, *, mode: str) -> int:
        self.by_mode(mode).default().update(is_default=False)
        return self.filter(id=plan_id).update(is_default=True)

    def record_drill(self, plan_id: int, *, drilled_at: Any = None) -> int:
        return self.filter(id=plan_id).update(last_drilled_at=drilled_at or timezone.now())

    def set_primary(self, plan_id: int) -> int:
        self.primary().update(is_primary=False)
        return self.filter(id=plan_id).update(is_primary=True)

    def plans_due_for_drill(self) -> list[Any]:
        return list(self.needs_drill().order_by("last_drilled_at", "id"))


class RestoreJobManager(TimestampedManagerBase):
    def get_queryset(self) -> RestoreJobQuerySet:
        return RestoreJobQuerySet(self.model, using=self._db)

    def planned(self) -> RestoreJobQuerySet:
        return self.get_queryset().planned()

    def preflight(self) -> RestoreJobQuerySet:
        return self.get_queryset().preflight()

    def running(self) -> RestoreJobQuerySet:
        return self.get_queryset().running()

    def verifying(self) -> RestoreJobQuerySet:
        return self.get_queryset().verifying()

    def succeeded(self) -> RestoreJobQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> RestoreJobQuerySet:
        return self.get_queryset().failed()

    def rolled_back(self) -> RestoreJobQuerySet:
        return self.get_queryset().rolled_back()

    def cancelled(self) -> RestoreJobQuerySet:
        return self.get_queryset().cancelled()

    def terminal(self) -> RestoreJobQuerySet:
        return self.get_queryset().terminal()

    def in_flight(self) -> RestoreJobQuerySet:
        return self.get_queryset().in_flight()

    def by_plan(self, plan_id: int) -> RestoreJobQuerySet:
        return self.get_queryset().by_plan(plan_id)

    def by_mode(self, mode: str) -> RestoreJobQuerySet:
        return self.get_queryset().by_mode(mode)

    def by_source_backup(self, backup_id: int) -> RestoreJobQuerySet:
        return self.get_queryset().by_source_backup(backup_id)

    def by_target_tenant(self, tenant_id: str) -> RestoreJobQuerySet:
        return self.get_queryset().by_target_tenant(tenant_id)

    def by_target(self, target: str) -> RestoreJobQuerySet:
        return self.get_queryset().by_target(target)

    def production_target(self) -> RestoreJobQuerySet:
        return self.get_queryset().production_target()

    def staging_target(self) -> RestoreJobQuerySet:
        return self.get_queryset().staging_target()

    def scratch_target(self) -> RestoreJobQuerySet:
        return self.get_queryset().scratch_target()

    def promoted(self) -> RestoreJobQuerySet:
        return self.get_queryset().promoted()

    def not_promoted(self) -> RestoreJobQuerySet:
        return self.get_queryset().not_promoted()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_succeeded(self) -> Any:
        return self.get_queryset().latest_succeeded()

    def overdue(self, moment: Any = None) -> RestoreJobQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def started_since(self, moment: Any) -> RestoreJobQuerySet:
        return self.get_queryset().started_since(moment)

    def completed_since(self, moment: Any) -> RestoreJobQuerySet:
        return self.get_queryset().completed_since(moment)

    def for_pitr(self) -> RestoreJobQuerySet:
        return self.get_queryset().for_pitr()

    def ordered_newest(self) -> RestoreJobQuerySet:
        return self.get_queryset().ordered_newest()

    def transition(self, restore_id: int, *, status: str, defaults: dict[str, Any] | None = None) -> int:
        payload = {"status": status}
        if defaults:
            payload.update(defaults)
        return self.filter(id=restore_id).update(**payload)

    def mark_preflight(self, restore_id: int) -> int:
        return self.transition(restore_id, status=RecoveryStatus.PREFLIGHT.value, defaults={"preflight_started_at": timezone.now()})

    def mark_running(self, restore_id: int) -> int:
        return self.transition(restore_id, status=RecoveryStatus.RUNNING.value, defaults={"started_at": timezone.now()})

    def mark_verifying(self, restore_id: int) -> int:
        return self.transition(restore_id, status=RecoveryStatus.VERIFYING.value, defaults={"verification_started_at": timezone.now()})

    def mark_succeeded(self, restore_id: int) -> int:
        return self.transition(restore_id, status=RecoveryStatus.SUCCEEDED.value, defaults={"completed_at": timezone.now()})

    def mark_failed(self, restore_id: int, *, error: str) -> int:
        return self.transition(restore_id, status=RecoveryStatus.FAILED.value, defaults={"error_message": error, "completed_at": timezone.now()})

    def mark_rolled_back(self, restore_id: int, *, reason: str = "") -> int:
        return self.transition(restore_id, status=RecoveryStatus.ROLLED_BACK.value, defaults={"error_message": reason, "completed_at": timezone.now()})

    def mark_cancelled(self, restore_id: int, *, reason: str = "") -> int:
        return self.transition(restore_id, status=RecoveryStatus.CANCELLED.value, defaults={"error_message": reason, "completed_at": timezone.now()})

    def mark_promoted(self, restore_id: int) -> int:
        return self.filter(id=restore_id).update(promoted_at=timezone.now())

    def active_for_tenant(self, tenant_id: str) -> RestoreJobQuerySet:
        return self.in_flight().by_target_tenant(tenant_id)

    def has_active_restore(self, *, target: str | None = None) -> bool:
        queryset = self.in_flight()
        if target:
            queryset = queryset.by_target(target)
        return queryset.exists()

    def success_rate_since(self, moment: Any) -> float:
        total = self.started_since(moment).count()
        if total == 0:
            return 0.0
        succeeded = self.succeeded().started_since(moment).count()
        return succeeded / total

    def average_duration_seconds_since(self, moment: Any) -> float:
        from django.db.models import Avg
        from django.db.models.functions import Extract

        result = self.started_since(moment).filter(started_at__isnull=False, completed_at__isnull=False).annotate(duration=Extract("completed_at", "epoch") - Extract("started_at", "epoch")).aggregate(avg=Avg("duration"))
        return float(result.get("avg") or 0.0)


class RestoreVerificationManager(TimestampedManagerBase):
    def get_queryset(self) -> RestoreVerificationQuerySet:
        return RestoreVerificationQuerySet(self.model, using=self._db)

    def by_restore_job(self, restore_job_id: int) -> RestoreVerificationQuerySet:
        return self.get_queryset().by_restore_job(restore_job_id)

    def passed(self) -> RestoreVerificationQuerySet:
        return self.get_queryset().passed()

    def failed(self) -> RestoreVerificationQuerySet:
        return self.get_queryset().failed()

    def by_check_name(self, check_name: str) -> RestoreVerificationQuerySet:
        return self.get_queryset().by_check_name(check_name)

    def by_check_type(self, check_type: str) -> RestoreVerificationQuerySet:
        return self.get_queryset().by_check_type(check_type)

    def latest_for_job(self, restore_job_id: int) -> Any:
        return self.get_queryset().latest_for_job(restore_job_id)

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def failed_since(self, moment: Any) -> RestoreVerificationQuerySet:
        return self.get_queryset().failed_since(moment)

    def ordered_by_sequence(self) -> RestoreVerificationQuerySet:
        return self.get_queryset().ordered_by_sequence()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def record(self, *, restore_job_id: int, check_name: str, check_type: str, passed: bool, defaults: dict[str, Any] | None = None) -> Any:
        payload = {"restore_job_id": restore_job_id, "check_name": check_name, "check_type": check_type, "passed": passed}
        if defaults:
            payload.update(defaults)
        return self.create(**payload)

    def all_passed_for_job(self, restore_job_id: int) -> bool:
        return not self.by_restore_job(restore_job_id).failed().exists()

    def summary_for_job(self, restore_job_id: int) -> dict[str, Any]:
        queryset = self.by_restore_job(restore_job_id)
        total = queryset.count()
        passed = queryset.passed().count()
        return {"restore_job_id": restore_job_id, "total": total, "passed": passed, "failed": total - passed, "all_passed": total > 0 and passed == total}