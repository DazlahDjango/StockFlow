from __future__ import annotations

from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, BackupScope, BackupStatus, BackupTrigger, BackupType, ConfigDefaults
from apps.configs.exceptions import BackupExecutionError, BackupNotUsableError, BackupVerificationError, StorageBackendUnavailableError
from apps.configs.managers.backup import BackupChainLinkManager, BackupJobManager, BackupManifestManager
from apps.configs.managers.encryption import EncryptionKeyManager
from apps.configs.managers.storage import StorageBackendManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.backup.chain import link_backup, parent_candidates
from apps.configs.services.backup.dump import cleanup_dump, dump_full_database, dump_tenant_subset, read_dump_bytes
from apps.configs.services.backup.verify import verify_backup_restore
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import build_backup_object_key, compute_checksum, generate_correlation_id, human_bytes, now, sanitize_error_message


def _active_storage_backends(*, requested_ids: list[int] | None = None) -> list[Any]:
    manager = StorageBackendManager()
    if requested_ids:
        backends = list(manager.alive().enabled().filter(id__in=requested_ids).order_by("-is_primary", "priority", "id"))
        if not backends:
            raise StorageBackendUnavailableError("None of the requested storage backends are available.")
        return backends
    backends = list(manager.alive().ordered_for_failover())
    if not backends:
        raise StorageBackendUnavailableError("No operational storage backends are configured.")
    return backends


def _select_encryption_key(*, purpose: str = "backup", tenant_id: str | None = None) -> Any:
    manager = EncryptionKeyManager()
    key = manager.resolve_active_for_purpose(purpose=purpose, tenant_id=tenant_id)
    return key


def _create_job(*, backup_type: str, scope: str, trigger: str, storage_backend_id: int | None, target_tenant_id: str, parent: Any | None, root: Any | None, encryption_key_id: int | None, correlation_id: str, created_by: str) -> Any:
    manager = BackupJobManager()
    payload = {"backup_type": backup_type, "scope": scope, "trigger": trigger, "storage_backend_id": storage_backend_id, "target_tenant_id": target_tenant_id, "parent_backup_id": parent.id if parent else None, "root_backup_id": root.id if root else None, "encryption_key_id": encryption_key_id, "correlation_id": correlation_id, "created_by": created_by, "scheduled_at": now(), "timeout_at": now() + timezone.timedelta(seconds=ConfigDefaults.JOB_LONG_TIMEOUT_SECONDS)}
    return manager.create(**payload)


def _store_payload_on_backend(*, backup: Any, backend: Any, payload: bytes, checksum: str, manifest_metadata: dict[str, Any] | None = None) -> Any:
    adapter = build_adapter_for_backend(backend)
    object_key = build_backup_object_key(tenant_id=backup.target_tenant_id or None, backup_type=backup.backup_type, backup_id=str(backup.id), filename=f"backup.{backup.backup_type}.bin")
    try:
        adapter.put(object_key, payload, checksum=checksum, metadata=manifest_metadata or {})
    except Exception as exc:
        raise BackupExecutionError(f"Upload to backend {backend.id} failed: {sanitize_error_message(exc)}.") from exc
    manifest_manager = BackupManifestManager()
    manifest = manifest_manager.record_manifest(backup_id=backup.id, storage_backend_id=backend.id, defaults={"object_key": object_key, "checksum": checksum, "size_bytes": len(payload), "is_present": True, "checksum_verified": True, "verified_at": now(), "metadata": manifest_metadata or {}})
    return manifest


def _fan_out_to_backends(*, backup: Any, payload: bytes, checksum: str, backends: list[Any]) -> list[Any]:
    manifests: list[Any] = []
    errors: list[str] = []
    for backend in backends:
        try:
            manifests.append(_store_payload_on_backend(backup=backup, backend=backend, payload=payload, checksum=checksum))
        except Exception as exc:
            errors.append(f"{backend.id}:{sanitize_error_message(exc)}")
            continue
    if not manifests:
        raise BackupExecutionError(f"All storage backends failed: {errors}.")
    return manifests


def create_backup(*, backup_type: str = BackupType.FULL.value, scope: str = BackupScope.DATABASE.value, trigger: str = BackupTrigger.MANUAL.value, target_tenant_id: str = "", storage_backend_ids: list[int] | None = None, actor: ConfigsActor, verify: bool = False, parent_backup_id: int | None = None, correlation_id: str | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_CREATED.value)
    if backup_type not in BackupType.values():
        raise BackupExecutionError(f"Unsupported backup type: {backup_type}.")
    if backup_type != BackupType.FULL.value:
        raise BackupExecutionError(f"{backup_type} backups are disabled until incremental backup semantics are implemented.")
    if scope not in BackupScope.values():
        raise BackupExecutionError(f"Unsupported backup scope: {scope}.")
    if scope != BackupScope.DATABASE.value:
        raise BackupExecutionError(f"{scope} backups are disabled until a scope-specific exporter is implemented.")
    correlation = correlation_id or generate_correlation_id()
    backends = _active_storage_backends(requested_ids=storage_backend_ids)
    parent = None
    root = None
    if backup_type != BackupType.FULL.value:
        if parent_backup_id is not None:
            parent = BackupJobManager().filter(id=parent_backup_id).first()
            if parent is None:
                raise BackupExecutionError(f"Parent backup {parent_backup_id} does not exist.")
        else:
            parent = parent_candidates(backup_type=backup_type, scope=scope, target_tenant_id=target_tenant_id)
        if parent is None and backup_type in (BackupType.INCREMENTAL.value, BackupType.DIFFERENTIAL.value, BackupType.SYNTHETIC.value):
            raise BackupExecutionError(f"{backup_type} backup requires a usable parent backup.")
        root = parent if parent and parent.backup_type == BackupType.FULL.value else (BackupJobManager().filter(id=parent.root_backup_id).first() if parent and parent.root_backup_id else parent)
    encryption_key = _select_encryption_key(purpose="backup", tenant_id=target_tenant_id or None)
    job = _create_job(backup_type=backup_type, scope=scope, trigger=trigger, storage_backend_id=backends[0].id, target_tenant_id=target_tenant_id, parent=parent, root=root, encryption_key_id=encryption_key.id if encryption_key else None, correlation_id=correlation, created_by=actor.actor_id)
    job_manager = BackupJobManager()
    dump_result = None
    verification: dict[str, Any] | None = None
    try:
        job_manager.mark_started(job.id, started_at=now())
        if scope == BackupScope.TENANT.value:
            dump_result = dump_tenant_subset(tenant_id=target_tenant_id)
        else:
            dump_result = dump_full_database()
        payload = read_dump_bytes(dump_path=dump_result.temporary_path)
        manifests = _fan_out_to_backends(backup=job, payload=payload, checksum=dump_result.checksum, backends=backends)
        with transaction.atomic():
            job_manager.mark_succeeded(job.id, checksum=dump_result.checksum, size_bytes=dump_result.payload_bytes, completed_at=now())
            if backup_type == BackupType.FULL.value and parent is None:
                link_backup(backup=job, parent=None)
            else:
                link_backup(backup=job, parent=parent)
        emit_success(actor=actor, action=AuditAction.BACKUP_CREATED.value, target_type="backup_job", target_id=str(job.id), correlation_id=correlation, parameters={"backup_type": backup_type, "scope": scope, "size_bytes": dump_result.payload_bytes, "human_size": human_bytes(dump_result.payload_bytes), "manifests": len(manifests), "storage_backends": [backend.id for backend in backends]})
        if verify or ConfigDefaults.BACKUP_VERIFY_AFTER_CREATE:
            refreshed = BackupJobManager().filter(id=job.id).first()
            verification = verify_backup_restore(backup=refreshed, actor=actor)
            if not verification.get("passed", False):
                raise BackupVerificationError(f"Backup {job.id} failed restore verification.")
        return {"backup_id": job.id, "backup_type": backup_type, "scope": scope, "status": BackupStatus.SUCCEEDED.value, "checksum": dump_result.checksum, "size_bytes": dump_result.payload_bytes, "manifests": len(manifests), "verification": verification}
    except Exception as exc:
        if verification is None or verification.get("passed", False):
            job_manager.mark_failed(job.id, error=sanitize_error_message(exc), completed_at=now())
        emit_failure(actor=actor, action=AuditAction.BACKUP_FAILED.value, target_type="backup_job", target_id=str(job.id), correlation_id=correlation, parameters={"backup_type": backup_type, "error": sanitize_error_message(exc)})
        raise
    finally:
        if dump_result is not None:
            cleanup_dump(dump_path=dump_result.temporary_path)


def create_full_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", **kwargs: Any) -> dict[str, Any]:
    return create_backup(backup_type=BackupType.FULL.value, scope=scope, target_tenant_id=target_tenant_id, actor=actor, **kwargs)


def create_incremental_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return create_backup(backup_type=BackupType.INCREMENTAL.value, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, actor=actor, **kwargs)


def create_differential_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return create_backup(backup_type=BackupType.DIFFERENTIAL.value, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, actor=actor, **kwargs)


def create_synthetic_backup(*, actor: ConfigsActor, scope: str = BackupScope.DATABASE.value, target_tenant_id: str = "", parent_backup_id: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return create_backup(backup_type=BackupType.SYNTHETIC.value, scope=scope, target_tenant_id=target_tenant_id, parent_backup_id=parent_backup_id, actor=actor, **kwargs)


def cancel_backup(*, backup_id: int, reason: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_FAILED.value)
    job_manager = BackupJobManager()
    backup = job_manager.filter(id=backup_id).first()
    if backup is None:
        raise BackupExecutionError(f"Backup {backup_id} not found.")
    if backup.is_terminal():
        raise BackupNotUsableError(f"Backup {backup_id} is already terminal ({backup.status}).")
    job_manager.mark_cancelled(backup_id, reason=sanitize_error_message(reason))
    emit_failure(actor=actor, action=AuditAction.BACKUP_FAILED.value, target_type="backup_job", target_id=str(backup_id), parameters={"cancelled": True, "reason": sanitize_error_message(reason)})
    return {"backup_id": backup_id, "status": BackupStatus.CANCELLED.value}


def prune_expired_backups(*, actor: ConfigsActor, policy: Any | None = None, cutoff: Any | None = None, dry_run: bool = False) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_PRUNED.value)
    if cutoff is None:
        from apps.configs.utils import compute_retention_cutoff
        from apps.configs.constants import RetentionUnit

        cutoff = compute_retention_cutoff(unit=RetentionUnit.DAY.value, amount=ConfigDefaults.BACKUP_DEFAULT_RETENTION_DAILY)
    job_manager = BackupJobManager()
    candidates = list(job_manager.prune_candidates(cutoff=cutoff))
    protected_roots = {backup.id for backup in job_manager.usable_for_restore().filter(backup_type=BackupType.FULL.value).order_by("-completed_at")[:1]}
    prunable: list[Any] = []
    skipped: list[dict[str, Any]] = []
    for candidate in candidates:
        if candidate.id in protected_roots:
            skipped.append({"backup_id": candidate.id, "reason": "protected_latest_full"})
            continue
        prunable.append(candidate)
    if dry_run:
        return {"dry_run": True, "prunable_count": len(prunable), "skipped": skipped, "prunable_ids": [backup.id for backup in prunable]}
    pruned_ids: list[int] = []
    for backup in prunable:
        try:
            manifest_manager = BackupManifestManager()
            manifests = list(manifest_manager.by_backup(backup.id).present())
            for manifest in manifests:
                backend = getattr(manifest, "storage_backend", None)
                if backend is None:
                    continue
                try:
                    adapter = build_adapter_for_backend(backend)
                    adapter.delete(manifest.object_key)
                except Exception:
                    continue
                manifest_manager.mark_missing(manifest.id)
            job_manager.mark_pruned(backup.id)
            pruned_ids.append(backup.id)
        except Exception as exc:
            skipped.append({"backup_id": backup.id, "reason": sanitize_error_message(exc)})
    emit_success(actor=actor, action=AuditAction.BACKUP_PRUNED.value, target_type="backup_job", target_id="", parameters={"pruned_count": len(pruned_ids), "pruned_ids": pruned_ids, "skipped": skipped, "cutoff": cutoff.isoformat()})
    return {"dry_run": False, "pruned_count": len(pruned_ids), "pruned_ids": pruned_ids, "skipped": skipped, "cutoff": cutoff.isoformat()}


def prune_backup_chain(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_PRUNED.value)
    backup = BackupJobManager().filter(id=backup_id).first()
    if backup is None:
        raise BackupExecutionError(f"Backup {backup_id} not found.")
    if backup.parent_backup_id is None:
        raise BackupExecutionError("Cannot prune a chain root; prune dependent backups first.")
    manifest_manager = BackupManifestManager()
    for manifest in manifest_manager.by_backup(backup.id).present():
        backend = getattr(manifest, "storage_backend", None)
        if backend is None:
            continue
        try:
            adapter = build_adapter_for_backend(backend)
            adapter.delete(manifest.object_key)
        except Exception:
            continue
        manifest_manager.mark_missing(manifest.id)
    BackupChainLinkManager().by_child(backup.id).update(is_intact=False, break_reason="pruned")
    BackupJobManager().mark_pruned(backup.id)
    emit_success(actor=actor, action=AuditAction.BACKUP_PRUNED.value, target_type="backup_job", target_id=str(backup.id), parameters={"chain_prune": True})
    return {"backup_id": backup.id, "status": BackupStatus.PRUNED.value}


def backup_status_summary(*, actor: ConfigsActor) -> dict[str, Any]:
    manager = BackupJobManager()
    return {"total": manager.count(), "by_status": manager.count_by_status(), "latest": manager.latest().id if manager.latest() else None, "latest_verified": manager.latest_verified().id if manager.latest_verified() else None, "unverified_count": manager.unverified().count(), "failed_count": manager.failed().count()}


def retry_failed_backup(*, backup_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.BACKUP_CREATED.value)
    original = BackupJobManager().filter(id=backup_id).first()
    if original is None:
        raise BackupExecutionError(f"Backup {backup_id} not found.")
    if original.status != BackupStatus.FAILED.value:
        raise BackupNotUsableError(f"Only failed backups can be retried ({original.status}).")
    return create_backup(backup_type=original.backup_type, scope=original.scope, trigger=BackupTrigger.MANUAL.value, target_tenant_id=original.target_tenant_id, storage_backend_ids=[original.storage_backend_id] if original.storage_backend_id else None, actor=actor, parent_backup_id=original.parent_backup_id, correlation_id=original.correlation_id)