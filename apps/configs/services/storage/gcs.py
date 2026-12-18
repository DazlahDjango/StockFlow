from __future__ import annotations

from typing import Any, BinaryIO, Iterator

from apps.configs.exceptions import StorageBackendConfigError, StorageObjectNotFoundError, StorageOperationError
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.utils import compute_checksum


class GCSStorageAdapter(StorageAdapter):
    backend_type = "gcs"

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(backend=backend, uri=uri, credentials=credentials, options=options)
        self.bucket_name = (credentials or {}).get("bucket") or (options or {}).get("bucket") or self._bucket_from_uri(uri)
        if not self.bucket_name:
            raise StorageBackendConfigError("GCS adapter requires a bucket.")
        self.project = (credentials or {}).get("project") or (options or {}).get("project") or ""
        self.credentials_path = (credentials or {}).get("credentials_path") or (options or {}).get("credentials_path") or ""
        self._client = None
        self._bucket = None

    def _bucket_from_uri(self, uri: str) -> str:
        if not uri or "://" not in uri:
            return ""
        return uri.split("://", 1)[1].split("/", 1)[0]

    def _get_bucket(self) -> Any:
        if self._bucket is not None:
            return self._bucket
        try:
            from google.cloud import storage as gcs_storage
        except Exception as exc:
            raise StorageOperationError(f"google-cloud-storage is required: {exc}.") from exc
        if self.credentials_path:
            self._client = gcs_storage.Client.from_service_account_json(self.credentials_path, project=self.project or None)
        else:
            self._client = gcs_storage.Client(project=self.project or None)
        self._bucket = self._client.bucket(self.bucket_name)
        return self._bucket

    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        bucket = self._get_bucket()
        payload = data if isinstance(data, (bytes, bytearray)) else data.read()
        computed = checksum or compute_checksum(bytes(payload))
        try:
            blob = bucket.blob(key)
            if metadata:
                blob.metadata = metadata
            blob.upload_from_string(bytes(payload))
        except Exception as exc:
            raise StorageOperationError(f"GCS put failed: {exc}.") from exc
        return StorageObject(key=key, size_bytes=len(payload), checksum=computed, metadata=metadata or {})

    def get(self, key: str) -> bytes:
        bucket = self._get_bucket()
        try:
            blob = bucket.blob(key)
            if not blob.exists():
                raise StorageObjectNotFoundError(f"Object not found: {key}.")
            return blob.download_as_bytes()
        except StorageObjectNotFoundError:
            raise
        except Exception as exc:
            raise StorageOperationError(f"GCS get failed: {exc}.") from exc

    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        bucket = self._get_bucket()
        try:
            blob = bucket.blob(key)
            if not blob.exists():
                raise StorageObjectNotFoundError(f"Object not found: {key}.")
            with blob.open("rb") as handle:
                while True:
                    chunk = handle.read(chunk_size)
                    if not chunk:
                        break
                    yield chunk
        except StorageObjectNotFoundError:
            raise
        except Exception as exc:
            raise StorageOperationError(f"GCS stream failed: {exc}.") from exc

    def delete(self, key: str) -> bool:
        bucket = self._get_bucket()
        try:
            blob = bucket.blob(key)
            if not blob.exists():
                return False
            blob.delete()
        except Exception as exc:
            raise StorageOperationError(f"GCS delete failed: {exc}.") from exc
        return True

    def exists(self, key: str) -> bool:
        bucket = self._get_bucket()
        try:
            return bucket.blob(key).exists()
        except Exception:
            return False

    def stat(self, key: str) -> StorageStat:
        bucket = self._get_bucket()
        try:
            blob = bucket.get_blob(key)
        except Exception:
            return StorageStat(key=key, exists=False)
        if blob is None:
            return StorageStat(key=key, exists=False)
        return StorageStat(key=key, size_bytes=int(blob.size or 0), checksum=str(blob.md5_hash or ""), exists=True, last_modified=str(blob.updated or ""), metadata=dict(blob.metadata or {}))

    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        bucket = self._get_bucket()
        try:
            blobs = bucket.list_blobs(prefix=prefix, max_results=limit)
        except Exception as exc:
            raise StorageOperationError(f"GCS list failed: {exc}.") from exc
        results: list[StorageObject] = []
        for blob in blobs:
            results.append(StorageObject(key=blob.name, size_bytes=int(blob.size or 0), last_modified=str(blob.updated or "")))
        return results

    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        data = self.get(key)
        return compute_checksum(data, algorithm=algorithm) == expected_checksum

    def health_check(self) -> StorageHealthResult:
        bucket = self._get_bucket()
        try:
            next(iter(bucket.list_blobs(max_results=1)), None)
            return StorageHealthResult(healthy=True, message="ok")
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc))

    def supports_streaming(self) -> bool:
        return True