from __future__ import annotations

from typing import Any, BinaryIO, Iterator

from apps.configs.exceptions import StorageBackendConfigError, StorageChecksumError, StorageObjectNotFoundError, StorageOperationError
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.utils import compute_checksum, compute_checksum_stream


class S3StorageAdapter(StorageAdapter):
    backend_type = "s3"

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(backend=backend, uri=uri, credentials=credentials, options=options)
        self.bucket = (credentials or {}).get("bucket") or (options or {}).get("bucket") or self._bucket_from_uri(uri)
        if not self.bucket:
            raise StorageBackendConfigError("S3 adapter requires a bucket.")
        self.region = (credentials or {}).get("region") or (options or {}).get("region") or "us-east-1"
        self.endpoint_url = (credentials or {}).get("endpoint_url") or (options or {}).get("endpoint_url") or ""
        self.access_key = (credentials or {}).get("access_key") or (options or {}).get("access_key") or ""
        self.secret_key = (credentials or {}).get("secret_key") or (options or {}).get("secret_key") or ""
        self._client = None

    def _bucket_from_uri(self, uri: str) -> str:
        if not uri or "://" not in uri:
            return ""
        return uri.split("://", 1)[1].split("/", 1)[0]

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            import boto3
        except Exception as exc:
            raise StorageOperationError(f"boto3 is required for S3 adapter: {exc}.") from exc
        kwargs: dict[str, Any] = {"region_name": self.region, "aws_access_key_id": self.access_key, "aws_secret_access_key": self.secret_key}
        if self.endpoint_url:
            kwargs["endpoint_url"] = self.endpoint_url
        self._client = boto3.client("s3", **kwargs)
        return self._client

    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        client = self._get_client()
        payload = data if isinstance(data, (bytes, bytearray)) else data.read()
        computed = checksum or compute_checksum(bytes(payload))
        try:
            client.put_object(Bucket=self.bucket, Key=key, Body=payload, Metadata=metadata or {})
        except Exception as exc:
            raise StorageOperationError(f"S3 put failed: {exc}.") from exc
        return StorageObject(key=key, size_bytes=len(payload), checksum=computed, metadata=metadata or {})

    def get(self, key: str) -> bytes:
        client = self._get_client()
        try:
            response = client.get_object(Bucket=self.bucket, Key=key)
        except client.exceptions.NoSuchKey as exc:
            raise StorageObjectNotFoundError(f"Object not found: {key}.") from exc
        except Exception as exc:
            raise StorageOperationError(f"S3 get failed: {exc}.") from exc
        return response["Body"].read()

    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        client = self._get_client()
        try:
            response = client.get_object(Bucket=self.bucket, Key=key)
        except client.exceptions.NoSuchKey as exc:
            raise StorageObjectNotFoundError(f"Object not found: {key}.") from exc
        except Exception as exc:
            raise StorageOperationError(f"S3 stream failed: {exc}.") from exc
        body = response["Body"]
        while True:
            chunk = body.read(chunk_size)
            if not chunk:
                break
            yield chunk

    def delete(self, key: str) -> bool:
        client = self._get_client()
        try:
            client.delete_object(Bucket=self.bucket, Key=key)
        except Exception as exc:
            raise StorageOperationError(f"S3 delete failed: {exc}.") from exc
        return True

    def exists(self, key: str) -> bool:
        client = self._get_client()
        try:
            client.head_object(Bucket=self.bucket, Key=key)
        except Exception:
            return False
        return True

    def stat(self, key: str) -> StorageStat:
        client = self._get_client()
        try:
            response = client.head_object(Bucket=self.bucket, Key=key)
        except Exception:
            return StorageStat(key=key, exists=False)
        return StorageStat(key=key, size_bytes=int(response.get("ContentLength", 0)), checksum=str(response.get("ETag", "")).strip('"'), exists=True, last_modified=str(response.get("LastModified", "")), metadata=dict(response.get("Metadata", {})))

    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        client = self._get_client()
        try:
            response = client.list_objects_v2(Bucket=self.bucket, Prefix=prefix, MaxKeys=limit)
        except Exception as exc:
            raise StorageOperationError(f"S3 list failed: {exc}.") from exc
        results: list[StorageObject] = []
        for item in response.get("Contents", []):
            results.append(StorageObject(key=item["Key"], size_bytes=int(item.get("Size", 0)), last_modified=str(item.get("LastModified", ""))))
        return results

    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        data = self.get(key)
        return compute_checksum(data, algorithm=algorithm) == expected_checksum

    def health_check(self) -> StorageHealthResult:
        client = self._get_client()
        try:
            client.head_bucket(Bucket=self.bucket)
            return StorageHealthResult(healthy=True, message="ok")
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc))

    def supports_streaming(self) -> bool:
        return True