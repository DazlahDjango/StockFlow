from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.constants import BackupStatus, BackupType
from apps.configs.managers.base import TimestampedManagerBase
from apps.configs.querysets.backup import BackupChainLinkQuerySet, BackupJobQuerySet, BackupManifestQuerySet


class BackupJobManager(TimestampedManagerBase):
    def get_queryset(self) -> BackupJobQuerySet:
        return BackupJobQuerySet(self.model, using=self._db)

    def queued(self) -> BackupJobQuerySet:
        return self.get_queryset().queued()

    def running(self) -> BackupJobQuerySet:
        return self.get_queryset().running()

    def succeeded(self) -> BackupJobQuerySet:
        return self.get_queryset().succeeded()

    def failed(self) -> BackupJobQuerySet:
        return self.get_queryset().failed()

    def verified(self) -> BackupJobQuerySet:
        return self.get_queryset().verified()

    def corrupted(self) -> BackupJobQuerySet:
        return self.get_queryset().corrupted()

    def pruned(self) -> BackupJobQuerySet:
        return self.get_queryset().pruned()

    def cancelled(self) -> BackupJobQuerySet:
        return self.get_queryset().cancelled()

    def terminal(self) -> BackupJobQuerySet:
        return self.get_queryset().terminal()

    def in_flight(self) -> BackupJobQuerySet:
        return self.get_queryset().in_flight()

    def usable_for_restore(self) -> BackupJobQuerySet:
        return self.get_queryset().usable_for_restore()

    def by_type(self, backup_type: str) -> BackupJobQuerySet:
        return self.get_queryset().by_type(backup_type)

    def full(self) -> BackupJobQuerySet:
        return self.get_queryset().full()

    def incremental(self) -> BackupJobQuerySet:
        return self.get_queryset().incremental()

    def differential(self) -> BackupJobQuerySet:
        return self.get_queryset().differential()

    def synthetic(self) -> BackupJobQuerySet:
        return self.get_queryset().synthetic()

    def cdp(self) -> BackupJobQuerySet:
        return self.get_queryset().cdp()

    def by_scope(self, scope: str) -> BackupJobQuerySet:
        return self.get_queryset().by_scope(scope)

    def by_storage_backend(self, storage_backend_id: int) -> BackupJobQuerySet:
        return self.get_queryset().by_storage_backend(storage_backend_id)

    def by_trigger(self, trigger: str) -> BackupJobQuerySet:
        return self.get_queryset().by_trigger(trigger)

    def for_tenant(self, tenant_id: str) -> BackupJobQuerySet:
        return self.get_queryset().for_tenant(tenant_id)

    def global_scope(self) -> BackupJobQuerySet:
        return self.get_queryset().global_scope()

    def latest(self) -> Any:
        return self.get_queryset().latest()

    def latest_for_type(self, backup_type: str) -> Any:
        return self.get_queryset().latest_for_type(backup_type)

    def latest_verified(self) -> Any:
        return self.get_queryset().latest_verified()

    def latest_verified_for_type(self, backup_type: str) -> Any:
        return self.get_queryset().latest_verified_for_type(backup_type)

    def verified_since(self, moment: Any) -> BackupJobQuerySet:
        return self.get_queryset().verified_since(moment)

    def created_since(self, moment: Any) -> BackupJobQuerySet:
        return self.get_queryset().created_since(moment)

    def started_between(self, start: Any, end: Any) -> BackupJobQuerySet:
        return self.get_queryset().started_between(start, end)

    def completed_between(self, start: Any, end: Any) -> BackupJobQuerySet:
        return self.get_queryset().completed_between(start, end)

    def overdue(self, moment: Any = None) -> BackupJobQuerySet:
        return self.get_queryset().overdue(moment=moment)

    def stale(self, *, older_than_seconds: int) -> BackupJobQuerySet:
        return self.get_queryset().stale(older_than_seconds=older_than_seconds)

    def with_chain_parent(self) -> BackupJobQuerySet:
        return self.get_queryset().with_chain_parent()

    def with_root_parent(self) -> BackupJobQuerySet:
        return self.get_queryset().with_root_parent()

    def chain_for_root(self, root_id: int) -> BackupJobQuerySet:
        return self.get_queryset().chain_for_root(root_id)

    def chain_for_backup(self, backup_id: int) -> BackupJobQuerySet:
        return self.get_queryset().chain_for_backup(backup_id)

    def unverified(self) -> BackupJobQuerySet:
        return self.get_queryset().unverified()

    def needs_verification(self, *, older_than_seconds: int = 0) -> BackupJobQuerySet:
        return self.get_queryset().needs_verification(older_than_seconds=older_than_seconds)

    def prune_candidates(self, cutoff: Any) -> BackupJobQuerySet:
        return self.get_queryset().prune_candidates(cutoff)

    def by_checksum(self, checksum: str) -> BackupJobQuerySet:
        return self.get_queryset().by_checksum(checksum)

    def by_key_id(self, key_id: int) -> BackupJobQuerySet:
        return self.get_queryset().by_key_id(key_id)

    def ordered_newest(self) -> BackupJobQuerySet:
        return self.get_queryset().ordered_newest()

    def ordered_oldest(self) -> BackupJobQuerySet:
        return self.get_queryset().ordered_oldest()

    def mark_started(self, backup_id: int, *, started_at: Any = None) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.RUNNING.value, started_at=started_at or timezone.now())

    def mark_succeeded(self, backup_id: int, *, checksum: str, size_bytes: int, completed_at: Any = None) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.SUCCEEDED.value, checksum=checksum, size_bytes=size_bytes, completed_at=completed_at or timezone.now())

    def mark_failed(self, backup_id: int, *, error: str, completed_at: Any = None) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.FAILED.value, error_message=error, completed_at=completed_at or timezone.now())

    def mark_verified(self, backup_id: int, *, verified_at: Any = None) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.VERIFIED.value, verified_at=verified_at or timezone.now())

    def mark_corrupted(self, backup_id: int, *, reason: str) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.CORRUPTED.value, error_message=reason)

    def mark_pruned(self, backup_id: int) -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.PRUNED.value)

    def mark_cancelled(self, backup_id: int, *, reason: str = "") -> int:
        return self.filter(id=backup_id).update(status=BackupStatus.CANCELLED.value, error_message=reason)

    def latest_good_for_restore(self, *, backup_type: str | None = None) -> Any:
        queryset = self.usable_for_restore()
        if backup_type:
            queryset = queryset.by_type(backup_type)
        return queryset.order_by("-completed_at", "-id").first()

    def latest_good_full(self) -> Any:
        return self.latest_good_for_restore(backup_type=BackupType.FULL.value)

    def latest_good_before(self, moment: Any) -> Any:
        return self.usable_for_restore().filter(completed_at__lte=moment).order_by("-completed_at", "-id").first()

    def chain_root(self, backup_id: int) -> Any:
        backup = self.filter(id=backup_id).first()
        if backup is None:
            return None
        root_id = getattr(backup, "root_backup_id", None) or backup.id
        return self.filter(id=root_id).first()

    def next_chain_sequence(self, root_id: int) -> int:
        from django.db.models import Max

        current = self.chain_for_root(root_id).aggregate(max_seq=Max("chain_sequence")).get("max_seq")
        return int(current or 0) + 1

    def chain_ids(self, root_id: int) -> list[int]:
        return list(self.chain_for_root(root_id).values_list("id", flat=True))

    def total_size_since(self, moment: Any) -> int:
        from django.db.models import Sum

        return int(self.created_since(moment).aggregate(total=Sum("size_bytes")).get("total") or 0)

    def count_by_type_since(self, moment: Any) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.created_since(moment).values_list("backup_type").annotate(total=Count("id")))

    def count_by_status(self) -> dict[str, int]:
        from django.db.models import Count

        return dict(self.values_list("status").annotate(total=Count("id")))

    def last_successful_for_scope(self, *, scope: str, tenant_id: str | None = None) -> Any:
        queryset = self.usable_for_restore().by_scope(scope)
        if tenant_id is None:
            queryset = queryset.global_scope()
        else:
            queryset = queryset.for_tenant(tenant_id)
        return queryset.order_by("-completed_at", "-id").first()


class BackupManifestManager(TimestampedManagerBase):
    def get_queryset(self) -> BackupManifestQuerySet:
        return BackupManifestQuerySet(self.model, using=self._db)

    def by_backup(self, backup_id: int) -> BackupManifestQuerySet:
        return self.get_queryset().by_backup(backup_id)

    def by_storage_backend(self, storage_backend_id: int) -> BackupManifestQuerySet:
        return self.get_queryset().by_storage_backend(storage_backend_id)

    def by_object_key(self, object_key: str) -> BackupManifestQuerySet:
        return self.get_queryset().by_object_key(object_key)

    def present(self) -> BackupManifestQuerySet:
        return self.get_queryset().present()

    def missing(self) -> BackupManifestQuerySet:
        return self.get_queryset().missing()

    def verified(self) -> BackupManifestQuerySet:
        return self.get_queryset().verified()

    def unverified(self) -> BackupManifestQuerySet:
        return self.get_queryset().unverified()

    def by_checksum(self, checksum: str) -> BackupManifestQuerySet:
        return self.get_queryset().by_checksum(checksum)

    def latest_for_backup(self, backup_id: int) -> Any:
        return self.get_queryset().latest_for_backup(backup_id)

    def for_backup_grouped_by_backend(self, backup_id: int) -> dict[int, BackupManifestQuerySet]:
        return self.get_queryset().for_backup_grouped_by_backend(backup_id)

    def missing_checksums(self) -> BackupManifestQuerySet:
        return self.get_queryset().missing_checksums()

    def prune_before(self, cutoff: Any) -> int:
        return self.get_queryset().prune_before(cutoff)

    def record_manifest(self, *, backup_id: int, storage_backend_id: int, defaults: dict[str, Any]) -> Any:
        payload = {"backup_id": backup_id, "storage_backend_id": storage_backend_id}
        payload.update(defaults)
        return self.create(**payload)

    def mark_present(self, manifest_id: int) -> int:
        return self.filter(id=manifest_id).update(is_present=True)

    def mark_missing(self, manifest_id: int) -> int:
        return self.filter(id=manifest_id).update(is_present=False, checksum_verified=False)

    def mark_checksum_verified(self, manifest_id: int, *, verified_checksum: str) -> int:
        return self.filter(id=manifest_id).update(checksum=verified_checksum, checksum_verified=True, verified_at=timezone.now())

    def mark_checksum_failed(self, manifest_id: int, *, reason: str = "") -> int:
        return self.filter(id=manifest_id).update(checksum_verified=False, error_message=reason)

    def per_backend_status(self, backup_id: int) -> dict[int, dict[str, Any]]:
        result: dict[int, dict[str, Any]] = {}
        for manifest in self.by_backup(backup_id).order_by("storage_backend_id", "id"):
            entry = result.setdefault(manifest.storage_backend_id, {"present": 0, "missing": 0, "verified": 0, "unverified": 0, "total": 0})
            entry["total"] += 1
            if manifest.is_present:
                entry["present"] += 1
            else:
                entry["missing"] += 1
            if manifest.checksum_verified:
                entry["verified"] += 1
            else:
                entry["unverified"] += 1
        return result

    def fully_replicated(self, backup_id: int, *, required_backends: list[int]) -> bool:
        present_backends = set(self.by_backup(backup_id).present().values_list("storage_backend_id", flat=True))
        return set(required_backends).issubset(present_backends)


class BackupChainLinkManager(TimestampedManagerBase):
    def get_queryset(self) -> BackupChainLinkQuerySet:
        return BackupChainLinkQuerySet(self.model, using=self._db)

    def by_root(self, root_backup_id: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().by_root(root_backup_id)

    def by_child(self, backup_id: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().by_child(backup_id)

    def by_parent(self, parent_backup_id: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().by_parent(parent_backup_id)

    def intact(self) -> BackupChainLinkQuerySet:
        return self.get_queryset().intact()

    def broken(self) -> BackupChainLinkQuerySet:
        return self.get_queryset().broken()

    def ordered_for_root(self, root_backup_id: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().ordered_for_root(root_backup_id)

    def deepest_first(self) -> BackupChainLinkQuerySet:
        return self.get_queryset().deepest_first()

    def by_depth(self, depth: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().by_depth(depth)

    def roots(self) -> BackupChainLinkQuerySet:
        return self.get_queryset().roots()

    def chain_depth_exceeded(self, max_depth: int) -> BackupChainLinkQuerySet:
        return self.get_queryset().chain_depth_exceeded(max_depth)

    def mark_broken(self, reason: str) -> int:
        return self.get_queryset().mark_broken(reason)

    def chain_ids_for_root(self, root_backup_id: int) -> list[int]:
        return self.get_queryset().chain_ids_for_root(root_backup_id)

    def add_link(self, *, root_backup_id: int, backup_id: int, parent_backup_id: int | None, sequence: int, depth: int) -> Any:
        return self.create(root_backup_id=root_backup_id, backup_id=backup_id, parent_backup_id=parent_backup_id, sequence=sequence, depth=depth, is_intact=True)

    def validate_chain(self, root_backup_id: int) -> dict[str, Any]:
        links = list(self.ordered_for_root(root_backup_id))
        broken: list[int] = [link.backup_id for link in links if not link.is_intact]
        sequences = [link.sequence for link in links]
        sequential = sequences == sorted(sequences) and len(set(sequences)) == len(sequences)
        orphaned = [link.backup_id for link in links if link.parent_backup_id is not None and link.parent_backup_id not in {existing.backup_id for existing in links}]
        return {"root_backup_id": root_backup_id, "length": len(links), "intact": not broken and sequential and not orphaned, "broken_ids": broken, "sequential": sequential, "orphaned_parents": orphaned}

    def latest_intact_for_root(self, root_backup_id: int) -> Any:
        return self.ordered_for_root(root_backup_id).intact().deepest_first().first()