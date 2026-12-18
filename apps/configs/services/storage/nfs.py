from __future__ import annotations

import os
from pathlib import Path
from typing import Any, BinaryIO, Iterator

from apps.configs.exceptions import StorageBackendConfigError, StorageChecksumError, StorageObjectNotFoundError, StorageOperationError
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.utils import compute_checksum, compute_file_checksum


class NFSStorageAdapter(StorageAdapter):
    backend_type = "nfs"

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(backend=backend, uri=uri, credentials=credentials, options=options)
        if not self.uri or not self.uri.startswith("/"):
            raise StorageBackendConfigError("NFS adapter requires an absolute mount path.")
        self.root = Path(self.uri)
        if not self.root.exists():
            raise StorageBackendConfigError(f"NFS mount path does not exist: {self.uri}.")
        if not os.access(str(self.root), os.W_OK):
            raise StorageBackendConfigError(f"NFS mount path is not writable: {self.uri}.")

    def _resolve(self, key: str) -> Path:
        if not key or key.startswith("/") or ".." in key.split("/"):
            raise StorageOperationError(f"Invalid storage key: {key}.")
        target = (self.root / key).resolve()
        if not str(target).startswith(str(self.root.resolve())):
            raise StorageOperationError(f"Storage key escapes mount: {key}.")
        return target

    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        target = self._resolve(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, (bytes, bytearray)):
            target.write_bytes(data)
            size = len(data)
            computed = checksum or compute_checksum(bytes(data))
        else:
            with open(target, "wb") as handle:
                handle.write(data.read())
            size = target.stat().st_size
            computed = checksum or compute_file_checksum(str(target))
        if checksum and computed != checksum:
            target.unlink(missing_ok=True)
            raise StorageChecksumError(f"Checksum mismatch for key '{key}'.")
        return StorageObject(key=key, size_bytes=size, checksum=computed, last_modified=str(target.stat().st_mtime), metadata=metadata or {})

    def get(self, key: str) -> bytes:
        target = self._resolve(key)
        if not target.exists():
            raise StorageObjectNotFoundError(f"Object not found: {key}.")
        return target.read_bytes()

    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        target = self._resolve(key)
        if not target.exists():
            raise StorageObjectNotFoundError(f"Object not found: {key}.")
        with open(target, "rb") as handle:
            while True:
                chunk = handle.read(chunk_size)
                if not chunk:
                    break
                yield chunk

    def delete(self, key: str) -> bool:
        target = self._resolve(key)
        if not target.exists():
            return False
        target.unlink()
        return True

    def exists(self, key: str) -> bool:
        return self._resolve(key).exists()

    def stat(self, key: str) -> StorageStat:
        target = self._resolve(key)
        if not target.exists():
            return StorageStat(key=key, exists=False)
        stats = target.stat()
        return StorageStat(key=key, size_bytes=stats.st_size, checksum=compute_file_checksum(str(target)), exists=True, last_modified=str(stats.st_mtime))

    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        base = self.root if not prefix else self._resolve(prefix)
        results: list[StorageObject] = []
        if base.is_file():
            stats = base.stat()
            return [StorageObject(key=str(base.relative_to(self.root)).replace(os.sep, "/"), size_bytes=stats.st_size, last_modified=str(stats.st_mtime))]
        for path in base.rglob("*"):
            if len(results) >= limit:
                break
            if not path.is_file():
                continue
            stats = path.stat()
            results.append(StorageObject(key=str(path.relative_to(self.root)).replace(os.sep, "/"), size_bytes=stats.st_size, last_modified=str(stats.st_mtime)))
        return results

    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        target = self._resolve(key)
        if not target.exists():
            raise StorageObjectNotFoundError(f"Object not found: {key}.")
        computed = compute_file_checksum(str(target), algorithm=algorithm)
        return computed == expected_checksum

    def health_check(self) -> StorageHealthResult:
        try:
            probe = self.root / ".configs_health_probe"
            probe.write_bytes(b"ok")
            probe.unlink()
            return StorageHealthResult(healthy=True, message="ok")
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc))

    def supports_streaming(self) -> bool:
        return True