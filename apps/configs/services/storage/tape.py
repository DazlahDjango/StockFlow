from __future__ import annotations

import json
from pathlib import Path
from typing import Any, BinaryIO, Iterator

from apps.configs.constants import ConfigDefaults
from apps.configs.exceptions import StorageBackendConfigError, StorageObjectNotFoundError, StorageOperationError
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.utils import build_tape_manifest_key, compute_checksum, compute_file_checksum, safe_json_dumps, safe_json_loads


class TapeStorageAdapter(StorageAdapter):
    backend_type = "tape"

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(backend=backend, uri=uri, credentials=credentials, options=options)
        self.manifest_root = Path((options or {}).get("manifest_root") or (credentials or {}).get("manifest_root") or "/var/lib/stockflow/tape-manifests")
        self.manifest_root.mkdir(parents=True, exist_ok=True)
        self.tape_label = self.uri or (options or {}).get("tape_label") or (credentials or {}).get("tape_label") or ""
        if not self.tape_label:
            raise StorageBackendConfigError("Tape adapter requires a tape label or uri.")
        self.offline_dir = Path((options or {}).get("offline_dir") or (credentials or {}).get("offline_dir") or self.manifest_root / "offline")
        self.offline_dir.mkdir(parents=True, exist_ok=True)

    def _manifest_path(self, key: str) -> Path:
        safe = key.replace("/", "_")
        return self.manifest_root / f"{safe}.json"

    def _write_manifest(self, key: str, entry: dict[str, Any]) -> None:
        manifest_path = self._manifest_path(key)
        manifest_path.write_text(safe_json_dumps(entry), encoding="utf-8")

    def _read_manifest(self, key: str) -> dict[str, Any]:
        manifest_path = self._manifest_path(key)
        if not manifest_path.exists():
            return {}
        return safe_json_loads(manifest_path.read_text(encoding="utf-8"), default={}) or {}

    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        payload = data if isinstance(data, (bytes, bytearray)) else data.read()
        computed = checksum or compute_checksum(bytes(payload))
        offline_path = self.offline_dir / self.tape_label / key.replace("/", "_")
        offline_path.parent.mkdir(parents=True, exist_ok=True)
        offline_path.write_bytes(bytes(payload))
        entry = {"key": key, "tape_label": self.tape_label, "size_bytes": len(payload), "checksum": computed, "metadata": metadata or {}, "offline_path": str(offline_path)}
        self._write_manifest(key, entry)
        return StorageObject(key=key, size_bytes=len(payload), checksum=computed, metadata=metadata or {})

    def get(self, key: str) -> bytes:
        entry = self._read_manifest(key)
        if not entry:
            raise StorageObjectNotFoundError(f"Tape manifest not found for key: {key}.")
        offline_path = Path(entry.get("offline_path", ""))
        if not offline_path.exists():
            raise StorageObjectNotFoundError(f"Tape offline copy not mounted for key: {key}. Restore the tape '{self.tape_label}' and retry.")
        return offline_path.read_bytes()

    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        data = self.get(key)
        for index in range(0, len(data), chunk_size):
            yield data[index:index + chunk_size]

    def delete(self, key: str) -> bool:
        entry = self._read_manifest(key)
        if not entry:
            return False
        offline_path = Path(entry.get("offline_path", ""))
        if offline_path.exists():
            offline_path.unlink()
        self._manifest_path(key).unlink(missing_ok=True)
        return True

    def exists(self, key: str) -> bool:
        return self._manifest_path(key).exists()

    def stat(self, key: str) -> StorageStat:
        entry = self._read_manifest(key)
        if not entry:
            return StorageStat(key=key, exists=False)
        offline_path = Path(entry.get("offline_path", ""))
        return StorageStat(key=key, size_bytes=int(entry.get("size_bytes", 0)), checksum=str(entry.get("checksum", "")), exists=offline_path.exists(), last_modified=str(offline_path.stat().st_mtime) if offline_path.exists() else "", metadata=dict(entry.get("metadata", {})))

    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        results: list[StorageObject] = []
        for manifest_path in self.manifest_root.glob("*.json"):
            if len(results) >= limit:
                break
            entry = safe_json_loads(manifest_path.read_text(encoding="utf-8"), default={}) or {}
            key = str(entry.get("key", ""))
            if prefix and not key.startswith(prefix):
                continue
            results.append(StorageObject(key=key, size_bytes=int(entry.get("size_bytes", 0)), checksum=str(entry.get("checksum", "")), metadata=dict(entry.get("metadata", {}))))
        return results

    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        entry = self._read_manifest(key)
        if not entry:
            return False
        offline_path = Path(entry.get("offline_path", ""))
        if not offline_path.exists():
            return False
        computed = compute_file_checksum(str(offline_path), algorithm=algorithm)
        return computed == expected_checksum

    def health_check(self) -> StorageHealthResult:
        try:
            probe_key = f"{ConfigDefaults.TAPE_MANIFEST_PREFIX}/health_probe.json"
            self.put(probe_key, b"ok")
            self.delete(probe_key)
            return StorageHealthResult(healthy=True, message="ok", details={"tape_label": self.tape_label})
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc), details={"tape_label": self.tape_label})

    def supports_streaming(self) -> bool:
        return False

    def supports_append(self) -> bool:
        return False

    def supports_snapshot(self) -> bool:
        return True

    def describe(self) -> dict[str, Any]:
        payload = super().describe()
        payload["tape_label"] = self.tape_label
        payload["manifest_root"] = str(self.manifest_root)
        return payload