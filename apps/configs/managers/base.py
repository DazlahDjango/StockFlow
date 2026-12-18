from __future__ import annotations

from typing import Any

from django.db import models

from apps.configs.querysets.base import AppendOnlyManagerBase, AppendOnlyQuerySet, JobQuerySet, PlatformManagerBase, PlatformQuerySet, SoftDeleteManagerBase, SoftDeleteQuerySet, TimestampedQuerySet


class TimestampedManagerBase(PlatformManagerBase):
    def get_queryset(self) -> TimestampedQuerySet:
        return TimestampedQuerySet(self.model, using=self._db)

    def stale(self, *, older_than_seconds: int) -> TimestampedQuerySet:
        return self.get_queryset().stale(older_than_seconds=older_than_seconds)

    def fresh(self, *, newer_than_seconds: int) -> TimestampedQuerySet:
        return self.get_queryset().fresh(newer_than_seconds=newer_than_seconds)


class JobManagerBase(PlatformManagerBase):
    def get_queryset(self) -> JobQuerySet:
        return JobQuerySet(self.model, using=self._db)

    def queued(self) -> JobQuerySet:
        return self.get_queryset().queued()

    def running(self) -> JobQuerySet:
        return self.get_queryset().running()

    def retrying(self) -> JobQuerySet:
        return self.get_queryset().retrying()

    def failed(self) -> JobQuerySet:
        return self.get_queryset().failed()

    def succeeded(self) -> JobQuerySet:
        return self.get_queryset().succeeded()

    def cancelled(self) -> JobQuerySet:
        return self.get_queryset().cancelled()

    def dead_letter(self) -> JobQuerySet:
        return self.get_queryset().dead_letter()

    def timed_out(self) -> JobQuerySet:
        return self.get_queryset().timed_out()

    def terminal(self) -> JobQuerySet:
        return self.get_queryset().terminal()

    def in_flight(self) -> JobQuerySet:
        return self.get_queryset().in_flight()

    def by_type(self, job_type: str) -> JobQuerySet:
        return self.get_queryset().by_type(job_type)

    def by_priority(self, priority: str) -> JobQuerySet:
        return self.get_queryset().by_priority(priority)

    def due(self, moment: Any = None) -> JobQuerySet:
        return self.get_queryset().due(moment=moment)

    def due_for_retry(self, moment: Any = None) -> JobQuerySet:
        return self.get_queryset().due_for_retry(moment=moment)

    def overdue(self, moment: Any = None) -> JobQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def with_stale_heartbeat(self, *, threshold_seconds: int = 300) -> JobQuerySet:
        return self.get_queryset().with_stale_heartbeat(threshold_seconds=threshold_seconds)

    def for_correlation(self, correlation_id: str) -> JobQuerySet:
        return self.get_queryset().for_correlation(correlation_id)

    def high_priority_first(self) -> JobQuerySet:
        return self.get_queryset().high_priority_first()

    def oldest_unfinished(self) -> JobQuerySet:
        return self.get_queryset().oldest_unfinished()

    def prune_terminal_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_terminal_before(cutoff)


class AppendOnlyDomainManagerBase(AppendOnlyManagerBase):
    def get_queryset(self) -> AppendOnlyQuerySet:
        return AppendOnlyQuerySet(self.model, using=self._db)

    def update(self, **kwargs: Any) -> int:
        raise PermissionError("Append-only manager does not permit update.")

    def delete(self) -> tuple[int, dict[str, int]]:
        raise PermissionError("Append-only manager does not permit delete.")

    def bulk_update(self, objs: Any, fields: Any, batch_size: int | None = None) -> int:
        raise PermissionError("Append-only manager does not permit bulk_update.")

    def bulk_create(self, objs: Any, *args: Any, **kwargs: Any) -> Any:
        raise PermissionError("Append-only manager does not permit bulk_create.")

    def latest_event(self) -> Any:
        return self.get_queryset().latest_event()

    def ordered_chain(self) -> AppendOnlyQuerySet:
        return self.get_queryset().ordered_chain()


class SoftDeleteDomainManagerBase(SoftDeleteManagerBase):
    def get_queryset(self) -> SoftDeleteQuerySet:
        return SoftDeleteQuerySet(self.model, using=self._db)

    def alive(self) -> SoftDeleteQuerySet:
        return self.get_queryset().alive()

    def deleted(self) -> SoftDeleteQuerySet:
        return self.get_queryset().deleted()

    def soft_delete(self) -> int:
        return self.get_queryset().soft_delete()

    def restore(self) -> int:
        return self.get_queryset().restore()


def build_manager(model_class: type[models.Model]) -> PlatformManagerBase:
    manager = PlatformManagerBase()
    manager.model = model_class
    return manager