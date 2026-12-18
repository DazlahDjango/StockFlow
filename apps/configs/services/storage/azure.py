from __future__ import annotations

from typing import Any, BinaryIO, Iterator

from apps.configs.exceptions import StorageBackendConfigError, StorageObjectNotFoundError, StorageOperationError
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.utils import compute_checksum


class AzureStorageAdapter(StorageAdapter):
    backend_type = "azure"

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(backend=backend, uri=uri, credentials=credentials, options=options)
        self.container_name = (credentials or {}).get("container") or (options or {}).get("container") or self._container_from_uri(uri)
        if not self.container_name:
            raise StorageBackendConfigError("Azure adapter requires a container.")
        self.account_name = (credentials or {}).get("account_name") or (options or {}).get("account_name") or ""
        self.account_key = (credentials or {}).get("account_key") or (options or {}).get("account_key") or ""
        self.connection_string = (credentials or {}).get("connection_string") or (options or {}).get("connection_string") or ""
        if not self.connection_string and (not self.account_name or not self.account_key):
            raise StorageBackendConfigError("Azure adapter requires connection_string or account_name+account_key.")
        self._container = None

    def _container_from_uri(self, uri: str) -> str:
        if not uri or "://" not in uri:
            return ""
        path = uri.split("://", 1)[1]
        parts = path.split("/")
        if len(parts) < 2:
            return ""
        return parts[1]

    def _get_container(self) -> Any:
        if self._container is not None:
            return self._container
        try:
            from azure.storage.blob import BlobServiceClient
        except Exception as exc:
            raise StorageOperationError(f"azure-storage-blob is required: {exc}.") from exc
        if self.connection_string:
            service = BlobServiceClient.from_connection_string(self.connection_string)
        else:
            service = BlobServiceClient(account_url=f"https://{self.account_name}.blob.core.windows.net", credential=self.account_key)
        self._container = service.get_container_client(self.container_name)
        return self._container

    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        container = self._get_container()
        payload = data if isinstance(data, (bytes, bytearray)) else data.read()
        computed = checksum or compute_checksum(bytes(payload))
        try:
            blob = container.get_blob_client(key)
            blob.upload_blob(bytes(payload), overwrite=True, metadata=metadata or None)
        except Exception as exc:
            raise StorageOperationError(f"Azure put failed: {exc}.") from exc
        return StorageObject(key=key, size_bytes=len(payload), checksum=computed, metadata=metadata or {})

    def get(self, key: str) -> bytes:
        container = self._get_container()
        try:
            blob = container.get_blob_client(key)
            return blob.download_blob().readall()
        except Exception as exc:
            if "BlobNotFound" in str(exc) or "ResourceNotFound" in str(exc):
                raise StorageObjectNotFoundError(f"Object not found: {key}.") from exc
            raise StorageOperationError(f"Azure get failed: {exc}.") from exc

    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        container = self._get_container()
        try:
            blob = container.get_blob_client(key)
            downloader = blob.download_blob()
            for chunk in downloader.chunks():
                yield chunk
        except Exception as exc:
            if "BlobNotFound" in str(exc):
                raise StorageObjectNotFoundError(f"Object not found: {key}.") from exc
            raise StorageOperationError(f"Azure stream failed: {exc}.") from exc

    def delete(self, key: str) -> bool:
        container = self._get_container()
        try:
            blob = container.get_blob_client(key)
            if not blob.exists():
                return False
            blob.delete_blob()
        except Exception as exc:
            raise StorageOperationError(f"Azure delete failed: {exc}.") from exc
        return True

    def exists(self, key: str) -> bool:
        container = self._get_container()
        try:
            return container.get_blob_client(key).exists()
        except Exception:
            return False

    def stat(self, key: str) -> StorageStat:
        container = self._get_container()
        try:
            blob = container.get_blob_client(key)
            if not blob.exists():
                return StorageStat(key=key, exists=False)
            props = blob.get_blob_properties()
        except Exception:
            return StorageStat(key=key, exists=False)
        return StorageStat(key=key, size_bytes=int(props.size or 0), checksum=str(props.content_settings.content_md5 or ""), exists=True, last_modified=str(props.last_modified or ""), metadata=dict(props.metadata or {}))

    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        container = self._get_container()
        try:
            blobs = container.list_blobs(name_starts_with=prefix or None)
        except Exception as exc:
            raise StorageOperationError(f"Azure list failed: {exc}.") from exc
        results: list[StorageObject] = []
        for blob in blobs:
            if len(results) >= limit:
                break
            results.append(StorageObject(key=blob.name, size_bytes=int(blob.size or 0), last_modified=str(blob.last_modified or "")))
        return results

    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        data = self.get(key)
        return compute_checksum(data, algorithm=algorithm) == expected_checksum

    def health_check(self) -> StorageHealthResult:
        container = self._get_container()
        try:
            container.exists()
            return StorageHealthResult(healthy=True, message="ok")
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc))

    def supports_streaming(self) -> bool:
        return True