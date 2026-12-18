from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import BackupStatus, BackupType
from apps.configs.querysets.base import TimestampedQuerySet


class BackupJobQuerySet(TimestampedQuerySet):
    def queued(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.QUEUED.value)

    def running(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.RUNNING.value)

    def succeeded(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.SUCCEEDED.value)

    def failed(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.FAILED.value)

    def verified(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.VERIFIED.value)

    def corrupted(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.CORRUPTED.value)

    def pruned(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.PRUNED.value)

    def cancelled(self) -> "BackupJobQuerySet":
        return self.filter(status=BackupStatus.CANCELLED.value)

    def terminal(self) -> "BackupJobQuerySet":
        return self.filter(status__in=(BackupStatus.SUCCEEDED.value, BackupStatus.FAILED.value, BackupStatus.VERIFIED.value, BackupStatus.CORRUPTED.value, BackupStatus.PRUNED.value, BackupStatus.CANCELLED.value))

    def in_flight(self) -> "BackupJobQuerySet":
        return self.filter(status__in=(BackupStatus.QUEUED.value, BackupStatus.RUNNING.value))

    def usable_for_restore(self) -> "BackupJobQuerySet":
        return self.filter(status__in=(BackupStatus.SUCCEEDED.value, BackupStatus.VERIFIED.value))

    def by_type(self, backup_type: str) -> "BackupJobQuerySet":
        return self.filter(backup_type=backup_type)

    def full(self) -> "BackupJobQuerySet":
        return self.by_type(BackupType.FULL.value)

    def incremental(self) -> "BackupJobQuerySet":
        return self.by_type(BackupType.INCREMENTAL.value)

    def differential(self) -> "BackupJobQuerySet":
        return self.by_type(BackupType.DIFFERENTIAL.value)

    def synthetic(self) -> "BackupJobQuerySet":
        return self.by_type(BackupType.SYNTHETIC.value)

    def cdp(self) -> "BackupJobQuerySet":
        return self.by_type(BackupType.CDP.value)

    def by_scope(self, scope: str) -> "BackupJobQuerySet":
        return self.filter(scope=scope)

    def by_storage_backend(self, storage_backend_id: int) -> "BackupJobQuerySet":
        return self.filter(storage_backend_id=storage_backend_id)

    def by_trigger(self, trigger: str) -> "BackupJobQuerySet":
        return self.filter(trigger=trigger)

    def for_tenant(self, tenant_id: str) -> "BackupJobQuerySet":
        if not tenant_id:
            return self.none()
        return self.filter(target_tenant_id=tenant_id)

    def global_scope(self) -> "BackupJobQuerySet":
        return self.filter(target_tenant_id__isnull=True)

    def latest(self) -> Any:
        return self.order_by("-created_at", "-id").first()

    def latest_for_type(self, backup_type: str) -> Any:
        return self.by_type(backup_type).order_by("-created_at", "-id").first()

    def latest_verified(self) -> Any:
        return self.verified().order_by("-verified_at", "-id").first()

    def latest_verified_for_type(self, backup_type: str) -> Any:
        return self.by_type(backup_type).verified().order_by("-verified_at", "-id").first()

    def verified_since(self, moment: Any) -> "BackupJobQuerySet":
        return self.verified().filter(verified_at__gte=moment)

    def created_since(self, moment: Any) -> "BackupJobQuerySet":
        return self.filter(created_at__gte=moment)

    def started_between(self, start: Any, end: Any) -> "BackupJobQuerySet":
        return self.filter(started_at__gte=start, started_at__lte=end)

    def completed_between(self, start: Any, end: Any) -> "BackupJobQuerySet":
        return self.filter(completed_at__gte=start, completed_at__lte=end)

    def overdue(self, moment: Any = None) -> "BackupJobQuerySet":
        reference = moment or timezone.now()
        return self.running().filter(timeout_at__isnull=False, timeout_at__lt=reference)

    def stale(self, *, older_than_seconds: int) -> "BackupJobQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.filter(created_at__lt=cutoff)

    def with_chain_parent(self) -> "BackupJobQuerySet":
        return self.filter(parent_backup_id__isnull=False)

    def with_root_parent(self) -> "BackupJobQuerySet":
        return self.filter(parent_backup_id__isnull=True)

    def chain_for_root(self, root_id: int) -> "BackupJobQuerySet":
        return self.filter(root_backup_id=root_id).order_by("chain_sequence", "created_at", "id")

    def chain_for_backup(self, backup_id: int) -> "BackupJobQuerySet":
        return self.filter(chain_backup_ids__contains=[backup_id])

    def unverified(self) -> "BackupJobQuerySet":
        return self.filter(verified_at__isnull=True).exclude(status__in=(BackupStatus.PRUNED.value, BackupStatus.CORRUPTED.value, BackupStatus.CANCELLED.value))

    def needs_verification(self, *, older_than_seconds: int = 0) -> "BackupJobQuerySet":
        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.unverified().filter(completed_at__isnull=False, completed_at__lte=cutoff)

    def prune_candidates(self, cutoff: Any) -> "BackupJobQuerySet":
        return self.usable_for_restore().filter(created_at__lt=cutoff)

    def by_checksum(self, checksum: str) -> "BackupJobQuerySet":
        if not checksum:
            return self.none()
        return self.filter(checksum=checksum)

    def by_key_id(self, key_id: int) -> "BackupJobQuerySet":
        return self.filter(encryption_key_id=key_id)

    def ordered_newest(self) -> "BackupJobQuerySet":
        return self.order_by("-created_at", "-id")

    def ordered_oldest(self) -> "BackupJobQuerySet":
        return self.order_by("created_at", "id")


class BackupManifestQuerySet(TimestampedQuerySet):
    def by_backup(self, backup_id: int) -> "BackupManifestQuerySet":
        return self.filter(backup_id=backup_id)

    def by_storage_backend(self, storage_backend_id: int) -> "BackupManifestQuerySet":
        return self.filter(storage_backend_id=storage_backend_id)

    def by_object_key(self, object_key: str) -> "BackupManifestQuerySet":
        if not object_key:
            return self.none()
        return self.filter(object_key=object_key)

    def present(self) -> "BackupManifestQuerySet":
        return self.filter(is_present=True)

    def missing(self) -> "BackupManifestQuerySet":
        return self.filter(is_present=False)

    def verified(self) -> "BackupManifestQuerySet":
        return self.filter(checksum_verified=True)

    def unverified(self) -> "BackupManifestQuerySet":
        return self.filter(checksum_verified=False)

    def by_checksum(self, checksum: str) -> "BackupManifestQuerySet":
        if not checksum:
            return self.none()
        return self.filter(checksum=checksum)

    def latest_for_backup(self, backup_id: int) -> Any:
        return self.by_backup(backup_id).order_by("-created_at", "-id").first()

    def for_backup_grouped_by_backend(self, backup_id: int) -> dict[int, "BackupManifestQuerySet"]:
        grouped: dict[int, list[Any]] = {}
        for manifest in self.by_backup(backup_id).order_by("storage_backend_id", "id"):
            grouped.setdefault(manifest.storage_backend_id, []).append(manifest)
        return {backend_id: BackupManifestQuerySet(self.model, using=self._db).filter(id__in=[m.id for m in items]) for backend_id, items in grouped.items()}

    def missing_checksums(self) -> "BackupManifestQuerySet":
        return self.filter(checksum="")

    def prune_before(self, cutoff: Any) -> int:
        return self.filter(created_at__lt=cutoff).delete()[0]


class BackupChainLinkQuerySet(TimestampedQuerySet):
    def by_root(self, root_backup_id: int) -> "BackupChainLinkQuerySet":
        return self.filter(root_backup_id=root_backup_id)

    def by_child(self, backup_id: int) -> "BackupChainLinkQuerySet":
        return self.filter(backup_id=backup_id)

    def by_parent(self, parent_backup_id: int) -> "BackupChainLinkQuerySet":
        return self.filter(parent_backup_id=parent_backup_id)

    def intact(self) -> "BackupChainLinkQuerySet":
        return self.filter(is_intact=True)

    def broken(self) -> "BackupChainLinkQuerySet":
        return self.filter(is_intact=False)

    def ordered_for_root(self, root_backup_id: int) -> "BackupChainLinkQuerySet":
        return self.by_root(root_backup_id).order_by("sequence", "id")

    def deepest_first(self) -> "BackupChainLinkQuerySet":
        return self.order_by("-depth", "-sequence")

    def by_depth(self, depth: int) -> "BackupChainLinkQuerySet":
        return self.filter(depth=depth)

    def roots(self) -> "BackupChainLinkQuerySet":
        return self.filter(parent_backup_id__isnull=True)

    def chain_depth_exceeded(self, max_depth: int) -> "BackupChainLinkQuerySet":
        return self.filter(depth__gt=max_depth)

    def mark_broken(self, reason: str) -> int:
        return self.intact().update(is_intact=False, break_reason=reason)

    def chain_ids_for_root(self, root_backup_id: int) -> list[int]:
        return list(self.by_root(root_backup_id).ordered_for_root(root_backup_id).values_list("backup_id", flat=True))