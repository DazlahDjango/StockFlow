from __future__ import annotations

from typing import Any

from apps.configs.managers.base import SoftDeleteDomainManagerBase, TimestampedManagerBase
from apps.configs.querysets.retention import RetentionPolicyQuerySet, RetentionRunQuerySet


class RetentionPolicyManager(SoftDeleteDomainManagerBase):
    def get_queryset(self) -> RetentionPolicyQuerySet:
        return RetentionPolicyQuerySet(self.model, using=self._db)

    def enabled(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().disabled()

    def by_name(self, name: str) -> RetentionPolicyQuerySet:
        return self.get_queryset().by_name(name)

    def by_strategy(self, strategy: str) -> RetentionPolicyQuerySet:
        return self.get_queryset().by_strategy(strategy)

    def by_backup_type(self, backup_type: str) -> RetentionPolicyQuerySet:
        return self.get_queryset().by_backup_type(backup_type)

    def for_backup_type(self, backup_type: str) -> RetentionPolicyQuerySet:
        return self.get_queryset().for_backup_type(backup_type)

    def for_tenant(self, tenant_id: str | None) -> RetentionPolicyQuerySet:
        return self.get_queryset().for_tenant(tenant_id)

    def global_scope(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().global_scope()

    def primary(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().primary()

    def ordered_by_priority(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().ordered_by_priority()

    def due_for_application(self, moment: Any = None) -> RetentionPolicyQuerySet:
        return self.get_queryset().due_for_application(moment=moment)

    def overdue(self, moment: Any = None) -> RetentionPolicyQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def applicable_for_backup(self, backup_type: str, tenant_id: str | None) -> RetentionPolicyQuerySet:
        return self.get_queryset().applicable_for_backup(backup_type, tenant_id)

    def has_gfs_tiers(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().has_gfs_tiers()

    def minimum_retention_enforced(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().minimum_retention_enforced()

    def legal_hold(self) -> RetentionPolicyQuerySet:
        return self.get_queryset().legal_hold()

    def get_by_name(self, name: str) -> Any:
        return self.alive().by_name(name).first()

    def resolve_policy(self, *, backup_type: str, tenant_id: str | None) -> Any:
        candidates = self.alive().applicable_for_backup(backup_type, tenant_id)
        for policy in candidates:
            if tenant_id is not None and policy.target_tenant_id == tenant_id:
                return policy
        for policy in candidates:
            if policy.target_tenant_id is None:
                return policy
        return candidates.first()

    def set_primary(self, policy_id: int) -> int:
        self.primary().update(is_primary=False)
        return self.filter(id=policy_id).update(is_primary=True)

    def apply_legal_hold(self, policy_id: int) -> int:
        return self.filter(id=policy_id).update(is_legal_hold=True)

    def release_legal_hold(self, policy_id: int) -> int:
        return self.filter(id=policy_id).update(is_legal_hold=False)

    def touch_next_run(self, policy_id: int, next_run_at: Any) -> int:
        return self.filter(id=policy_id).update(next_run_at=next_run_at)


class RetentionRunManager(TimestampedManagerBase):
    def get_queryset(self) -> RetentionRunQuerySet:
        return RetentionRunQuerySet(self.model, using=self._db)

    def by_policy(self, policy_id: int) -> RetentionRunQuerySet:
        return self.get_queryset().by_policy(policy_id)

    def succeeded(self) -> RetentionRunQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> RetentionRunQuerySet:
        return self.get_queryset().failed()

    def running(self) -> RetentionRunQuerySet:
        return self.get_queryset().running()

    def queued(self) -> RetentionRunQuerySet:
        return self.get_queryset().queued()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_policy(self, policy_id: int) -> Any:
        return self.get_queryset().latest_for_policy(policy_id)

    def started_since(self, moment: Any) -> RetentionRunQuerySet:
        return self.get_queryset().started_since(moment)

    def started_between(self, start: Any, end: Any) -> RetentionRunQuerySet:
        return self.get_queryset().started_between(start, end)

    def with_deletions(self) -> RetentionRunQuerySet:
        return self.get_queryset().with_deletions()

    def with_errors(self) -> RetentionRunQuerySet:
        return self.get_queryset().with_errors()

    def oldest_incomplete(self) -> RetentionRunQuerySet:
        return self.get_queryset().oldest_incomplete()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def start_run(self, *, policy_id: int, defaults: dict[str, Any]) -> Any:
        payload = {"policy_id": policy_id, "status": "running", "started_at": __import__("django.utils.timezone", fromlist=["now"]).now()}
        payload.update(defaults)
        return self.create(**payload)

    def finish_run(self, run_id: int, *, status: str, deleted_count: int = 0, error_count: int = 0, defaults: dict[str, Any] | None = None) -> int:
        from django.utils import timezone

        payload = {"status": status, "deleted_count": deleted_count, "error_count": error_count, "completed_at": timezone.now()}
        if defaults:
            payload.update(defaults)
        return self.filter(id=run_id).update(**payload)

    def total_deleted_since(self, moment: Any) -> int:
        from django.db.models import Sum

        return int(self.started_since(moment).aggregate(total=Sum("deleted_count")).get("total") or 0)