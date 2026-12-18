from __future__ import annotations

import os
import tempfile
from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.constants import AuditAction, BackupStatus, ConfigDefaults
from apps.configs.exceptions import BackupExecutionError, BackupNotFoundError, BackupVerificationError
from apps.configs.managers.backup import BackupJobManager, BackupManifestManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.backup.dump import cleanup_dump, drop_scratch_database, dump_full_database, read_dump_bytes, restore_dump_to_scratch
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import compute_checksum, generate_correlation_id, now, sanitize_error_message


def _fetch_manifest_bytes(*, manifest: Any) -> bytes:
    backend = getattr(manifest, "storage_backend", None)
    if backend is None:
        raise BackupVerificationError(f"Manifest {manifest.id} has no storage backend.")
    adapter = build_adapter_for_backend(backend)
    if not adapter.exists(manifest.object_key):
        raise BackupVerificationError(f"Object '{manifest.object_key}' is missing from backend {backend.id}.")
    return adapter.get(manifest.object_key)


def verify_manifest(*, manifest: Any) -> dict[str, Any]:
    backend = getattr(manifest, "storage_backend", None)
    if backend is None:
        return {"manifest_id": manifest.id, "passed": False, "error": "no storage backend"}
    try:
        adapter = build_adapter_for_backend(backend)
        exists = adapter.exists(manifest.object_key)
        if not exists:
            return {"manifest_id": manifest.id, "passed": False, "error": "object missing", "object_key": manifest.object_key}
        if not manifest.checksum:
            return {"manifest_id": manifest.id, "passed": True, "error": "", "object_key": manifest.object_key, "checksum_verified": False}
        verified = adapter.verify_checksum(manifest.object_key, expected_checksum=manifest.checksum, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
        return {"manifest_id": manifest.id, "passed": bool(verified), "error": "" if verified else "checksum mismatch", "object_key": manifest.object_key, "checksum_verified": bool(verified)}
    except Exception as exc:
        return {"manifest_id": manifest.id, "passed": False, "error": sanitize_error_message(exc), "object_key": manifest.object_key}


def verify_backup_checksums(*, backup: Any) -> dict[str, Any]:
    if backup is None:
        raise BackupNotFoundError("Backup is required.")
    manifest_manager = BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id).present())
    if not manifests:
        return {"backup_id": backup.id, "total": 0, "passed": 0, "failed": 0, "results": [], "all_passed": False}
    results = [verify_manifest(manifest=manifest) for manifest in manifests]
    passed = sum(1 for result in results if result["passed"])
    failed = [result for result in results if not result["passed"]]
    return {"backup_id": backup.id, "total": len(results), "passed": passed, "failed": len(failed), "results": results, "all_passed": passed == len(results) and not failed}


def verify_backup_restore(*, backup: Any, actor: ConfigsActor, scratch_database: str | None = None) -> dict[str, Any]:
    from apps.configs.services.backup.chain import chain_for_restore, validate_chain

    if backup is None:
        raise BackupNotFoundError("Backup is required.")
    correlation_id = generate_correlation_id()
    checksum_report = verify_backup_checksums(backup=backup)
    chain_report = validate_chain(backup=backup)
    scratch_db = scratch_database or f"configs_verify_{backup.id}_{int(now().timestamp())}"
    restored = False
    try:
        if not chain_report.get("intact", False):
            raise BackupVerificationError(f"Chain is broken: {chain_report.get('broken_backups')}.")
        chain = chain_for_restore(backup=backup)
        for member in chain:
            manifest_manager = BackupManifestManager()
            manifests = list(manifest_manager.by_backup(member.id).present())
            if not manifests:
                raise BackupVerificationError(f"Backup {member.id} has no manifests to restore.")
            manifest = manifests[0]
            data = _fetch_manifest_bytes(manifest=manifest)
            with tempfile.NamedTemporaryFile(prefix=f"configs_verify_{member.id}_", suffix=".dump", delete=False) as handle:
                handle.write(data)
                dump_path = handle.name
            try:
                restore_dump_to_scratch(dump_path=dump_path, scratch_database=scratch_db)
                restored = True
            finally:
                cleanup_dump(dump_path=dump_path)
        verification = {"backup_id": backup.id, "chain_length": len(chain), "checksum": checksum_report, "chain": chain_report, "restore_succeeded": restored, "scratch_database": scratch_db, "verified_at": now().isoformat()}
        passed = bool(checksum_report.get("all_passed")) and bool(chain_report.get("intact")) and restored
        verification["passed"] = passed
        backup_manager = BackupJobManager()
        if passed:
            backup_manager.mark_verified(backup.id)
            emit_success(actor=actor, action=AuditAction.BACKUP_VERIFIED.value, target_type="backup_job", target_id=str(backup.id), correlation_id=correlation_id, parameters={"chain_length": len(chain), "scratch_database": scratch_db})
        else:
            backup_manager.mark_corrupted(backup.id, reason="restore verification failed")
            emit_failure(actor=actor, action=AuditAction.BACKUP_VERIFICATION_FAILED.value, target_type="backup_job", target_id=str(backup.id), correlation_id=correlation_id, parameters={"chain_length": len(chain), "scratch_database": scratch_db})
        return verification
    except Exception as exc:
        BackupJobManager().mark_corrupted(backup.id, reason=sanitize_error_message(exc))
        emit_failure(actor=actor, action=AuditAction.BACKUP_VERIFICATION_FAILED.value, target_type="backup_job", target_id=str(backup.id), correlation_id=correlation_id, parameters={"error": sanitize_error_message(exc)})
        return {"backup_id": backup.id, "passed": False, "error": sanitize_error_message(exc), "checksum": checksum_report, "chain": chain_report, "scratch_database": scratch_db, "verified_at": now().isoformat()}
    finally:
        try:
            drop_scratch_database(scratch_database=scratch_db)
        except Exception:
            pass


def verify_backup_metadata(*, backup: Any) -> dict[str, Any]:
    if backup is None:
        raise BackupNotFoundError("Backup is required.")
    manifest_manager = BackupManifestManager()
    manifests = list(manifest_manager.by_backup(backup.id))
    issues: list[str] = []
    if not manifests:
        issues.append("no manifests")
    for manifest in manifests:
        if not manifest.is_present:
            issues.append(f"manifest {manifest.id} marked missing")
        if manifest.checksum_verified is False:
            issues.append(f"manifest {manifest.id} checksum unverified")
    return {"backup_id": backup.id, "manifest_count": len(manifests), "issues": issues, "clean": not issues}


def verify_newest_backup(*, actor: ConfigsActor) -> dict[str, Any]:
    backup = BackupJobManager().usable_for_restore().order_by("-completed_at", "-id").first()
    if backup is None:
        return {"verified": False, "message": "No usable backup found."}
    return verify_backup_restore(backup=backup, actor=actor)


def verify_all_unverified(*, actor: ConfigsActor, limit: int = 10) -> list[dict[str, Any]]:
    backups = list(BackupJobManager().needs_verification().order_by("completed_at", "id")[:limit])
    results: list[dict[str, Any]] = []
    for backup in backups:
        results.append(verify_backup_restore(backup=backup, actor=actor))
    return results


def mark_verification_failed(*, backup_id: int, reason: str, actor: ConfigsActor) -> None:
    BackupJobManager().mark_corrupted(backup_id, reason=sanitize_error_message(reason))
    emit_failure(actor=actor, action=AuditAction.BACKUP_VERIFICATION_FAILED.value, target_type="backup_job", target_id=str(backup_id), parameters={"reason": sanitize_error_message(reason)})