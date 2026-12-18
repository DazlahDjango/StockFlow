from __future__ import annotations

from typing import Any

from apps.configs.querysets.base import SoftDeleteQuerySet, TimestampedQuerySet


class RetentionPolicyQuerySet(SoftDeleteQuerySet):
    def enabled(self) -> "RetentionPolicyQuerySet":
        return self.filter(is_enabled=True)

    def disabled(self) -> "RetentionPolicyQuerySet":
        return self.filter(is_enabled=False)

    def by_name(self, name: str) -> "RetentionPolicyQuerySet":
        if not name:
            return self.none()
        return self.filter(name=name)

    def by_strategy(self, strategy: str) -> "RetentionPolicyQuerySet":
        return self.filter(strategy=strategy)

    def by_backup_type(self, backup_type: str) -> "RetentionPolicyQuerySet":
        return self.filter(backup_type=backup_type)

    def for_backup_type(self, backup_type: str) -> "RetentionPolicyQuerySet":
        return self.filter(backup_type__in=(backup_type, "")).enabled()

    def for_tenant(self, tenant_id: str | None) -> "RetentionPolicyQuerySet":
        if tenant_id is None:
            return self.filter(target_tenant_id__isnull=True)
        return self.filter(target_tenant_id=tenant_id)

    def global_scope(self) -> "RetentionPolicyQuerySet":
        return self.filter(target_tenant_id__isnull=True)

    def primary(self) -> "RetentionPolicyQuerySet":
        return self.filter(is_primary=True)

    def ordered_by_priority(self) -> "RetentionPolicyQuerySet":
        return self.order_by("-is_primary", "-priority", "name", "id")

    def due_for_application(self, moment: Any = None) -> "RetentionPolicyQuerySet":
        return self.enabled().filter(next_run_at__isnull=False)

    def overdue(self, moment: Any = None) -> "RetentionPolicyQuerySet":
        from django.utils import timezone

        reference = moment or timezone.now()
        return self.enabled().filter(next_run_at__isnull=False, next_run_at__lt=reference)

    def applicable_for_backup(self, backup_type: str, tenant_id: str | None) -> "RetentionPolicyQuerySet":
        return self.for_backup_type(backup_type).filter(target_tenant_id__in=[tenant_id] if tenant_id else [None]).ordered_by_priority()

    def has_gfs_tiers(self) -> "RetentionPolicyQuerySet":
        return self.filter(strategy="gfs")

    def minimum_retention_enforced(self) -> "RetentionPolicyQuerySet":
        return self.filter(minimum_retention_days__gt=0)

    def legal_hold(self) -> "RetentionPolicyQuerySet":
        return self.filter(is_legal_hold=True)


class RetentionRunQuerySet(TimestampedQuerySet):
    def by_policy(self, policy_id: int) -> "RetentionRunQuerySet":
        return self.filter(policy_id=policy_id)

    def succeeded(self) -> "RetentionRunQuerySet":
        return self.filter(status="succeeded")

    def failed(self) -> "RetentionRunQuerySet":
        return self.filter(status="failed")

    def running(self) -> "RetentionRunQuerySet":
        return self.filter(status="running")

    def queued(self) -> "RetentionRunQuerySet":
        return self.filter(status="queued")

    def latest(self) -> Any:
        return self.order_by("-started_at", "-id").first()

    def latest_for_policy(self, policy_id: int) -> Any:
        return self.by_policy(policy_id).order_by("-started_at", "-id").first()

    def started_since(self, moment: Any) -> "RetentionRunQuerySet":
        return self.filter(started_at__gte=moment)

    def started_between(self, start: Any, end: Any) -> "RetentionRunQuerySet":
        return self.filter(started_at__gte=start, started_at__lte=end)

    def with_deletions(self) -> "RetentionRunQuerySet":
        return self.filter(deleted_count__gt=0)

    def with_errors(self) -> "RetentionRunQuerySet":
        return self.filter(error_count__gt=0)

    def oldest_incomplete(self) -> "RetentionRunQuerySet":
        return self.filter(status__in=("queued", "running")).order_by("started_at", "id")

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(started_at__lt=cutoff).delete()[0]