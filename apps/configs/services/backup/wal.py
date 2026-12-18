from __future__ import annotations

import base64
import os
from dataclasses import dataclass, field
from typing import Any

from apps.configs.constants import ConfigDefaults
from apps.configs.exceptions import BackupExecutionError, WalArchiveError
from apps.configs.managers.backup import BackupJobManager
from apps.configs.services.storage import build_adapter_for_backend
from apps.configs.utils import build_wal_object_key, compute_checksum, now, sanitize_error_message


@dataclass
class WalArchiveState:
    segment_name: str
    timeline: int
    size_bytes: int
    checksum: str
    object_key: str
    storage_backend_id: int
    archived_at: str
    metadata: dict[str, Any] = field(default_factory=dict)


def wal_object_key(*, timeline: int, segment_name: str) -> str:
    return build_wal_object_key(timeline=timeline, segment=segment_name)


def archive_wal_segment(*, timeline: int, segment_name: str, data: bytes, storage_backend: Any, checksum: str | None = None) -> WalArchiveState:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required for WAL archiving.")
    if not segment_name:
        raise WalArchiveError("WAL segment name is required.")
    if not isinstance(data, (bytes, bytearray)):
        raise WalArchiveError("WAL segment data must be bytes.")
    adapter = build_adapter_for_backend(storage_backend)
    key = wal_object_key(timeline=timeline, segment_name=segment_name)
    computed = checksum or compute_checksum(bytes(data), algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
    try:
        obj = adapter.put(key, bytes(data), checksum=computed)
    except Exception as exc:
        raise WalArchiveError(f"WAL archive put failed: {sanitize_error_message(exc)}.") from exc
    return WalArchiveState(segment_name=segment_name, timeline=timeline, size_bytes=len(data), checksum=computed, object_key=key, storage_backend_id=getattr(storage_backend, "id", 0), archived_at=now().isoformat(), metadata={"adapter": getattr(adapter, "backend_type", "")})


def list_archived_wal_segments(*, storage_backend: Any, timeline: int | None = None, limit: int = 10000) -> list[dict[str, Any]]:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required to list WAL segments.")
    adapter = build_adapter_for_backend(storage_backend)
    prefix = f"wal/t{timeline:08d}/" if timeline is not None else "wal/"
    try:
        objects = adapter.list_objects(prefix=prefix, limit=limit)
    except Exception as exc:
        raise WalArchiveError(f"WAL list failed: {sanitize_error_message(exc)}.") from exc
    return [{"key": obj.key, "size_bytes": obj.size_bytes, "checksum": obj.checksum, "last_modified": obj.last_modified} for obj in objects if obj.key.endswith(".wal") or ".wal" in obj.key]


def fetch_wal_segment(*, storage_backend: Any, object_key: str) -> bytes:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required.")
    adapter = build_adapter_for_backend(storage_backend)
    try:
        return adapter.get(object_key)
    except Exception as exc:
        raise WalArchiveError(f"WAL fetch failed for '{object_key}': {sanitize_error_message(exc)}.") from exc


def verify_wal_segment(*, storage_backend: Any, object_key: str, expected_checksum: str) -> bool:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required.")
    adapter = build_adapter_for_backend(storage_backend)
    try:
        return adapter.verify_checksum(object_key, expected_checksum=expected_checksum, algorithm=ConfigDefaults.CHECKSUM_ALGORITHM)
    except Exception:
        return False


def delete_wal_segment(*, storage_backend: Any, object_key: str) -> bool:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required.")
    adapter = build_adapter_for_backend(storage_backend)
    try:
        return adapter.delete(object_key)
    except Exception as exc:
        raise WalArchiveError(f"WAL delete failed for '{object_key}': {sanitize_error_message(exc)}.") from exc


def wal_archive_health(*, storage_backend: Any) -> dict[str, Any]:
    if not storage_backend:
        return {"healthy": False, "message": "No storage backend configured.", "segments": 0}
    try:
        adapter = build_adapter_for_backend(storage_backend)
        objects = adapter.list_objects(prefix="wal/", limit=10)
        return {"healthy": True, "message": "ok", "segments": len(objects), "storage_backend_id": getattr(storage_backend, "id", 0)}
    except Exception as exc:
        return {"healthy": False, "message": sanitize_error_message(exc), "segments": 0, "storage_backend_id": getattr(storage_backend, "id", 0)}


def prune_wal_segments(*, storage_backend: Any, before_moment: Any, limit: int = 1000) -> int:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required for WAL pruning.")
    adapter = build_adapter_for_backend(storage_backend)
    deleted = 0
    try:
        objects = adapter.list_objects(prefix="wal/", limit=limit)
    except Exception as exc:
        raise WalArchiveError(f"WAL prune list failed: {sanitize_error_message(exc)}.") from exc
    for obj in objects:
        last_modified = getattr(obj, "last_modified", "")
        if not last_modified:
            continue
        try:
            from datetime import datetime

            parsed = datetime.fromisoformat(last_modified.replace("Z", "+00:00"))
        except Exception:
            continue
        if parsed < before_moment:
            try:
                adapter.delete(obj.key)
                deleted += 1
            except Exception:
                continue
    return deleted


def restore_wal_for_pitr(*, storage_backend: Any, segments: list[str], target_directory: str) -> dict[str, Any]:
    if not storage_backend:
        raise WalArchiveError("Storage backend is required for WAL restore.")
    if not segments:
        raise WalArchiveError("WAL segments are required.")
    os.makedirs(target_directory, exist_ok=True)
    restored: list[str] = []
    for object_key in segments:
        data = fetch_wal_segment(storage_backend=storage_backend, object_key=object_key)
        filename = os.path.basename(object_key)
        target_path = os.path.join(target_directory, filename)
        with open(target_path, "wb") as handle:
            handle.write(data)
        restored.append(target_path)
    return {"target_directory": target_directory, "restored_count": len(restored), "restored_files": restored}


def wal_segment_timeline(*, segment_name: str) -> int:
    if not segment_name or len(segment_name) < 8:
        return 0
    try:
        return int(segment_name[:8], 16)
    except Exception:
        return 0


def wal_segment_sequence(*, segment_name: str) -> int:
    if not segment_name or len(segment_name) < 24:
        return 0
    try:
        return int(segment_name[8:], 16)
    except Exception:
        return 0


def latest_wal_segment_name(*, storage_backend: Any, timeline: int | None = None) -> str | None:
    segments = list_archived_wal_segments(storage_backend=storage_backend, timeline=timeline, limit=10000)
    if not segments:
        return None
    segments.sort(key=lambda item: wal_segment_sequence(segment_name=os.path.basename(item["key"])))
    return os.path.basename(segments[-1]["key"])