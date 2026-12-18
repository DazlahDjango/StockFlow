from __future__ import annotations

from typing import Any, Type

from apps.configs.constants import StorageBackendType
from apps.configs.exceptions import StorageAdapterNotImplementedError, StorageBackendConfigError, StorageBackendNotFoundError
from apps.configs.services.storage.azure import AzureStorageAdapter
from apps.configs.services.storage.base import StorageAdapter
from apps.configs.services.storage.gcs import GCSStorageAdapter
from apps.configs.services.storage.local import LocalStorageAdapter
from apps.configs.services.storage.nfs import NFSStorageAdapter
from apps.configs.services.storage.s3 import S3StorageAdapter
from apps.configs.services.storage.tape import TapeStorageAdapter


ADAPTER_REGISTRY: dict[str, Type[StorageAdapter]] = {
    StorageBackendType.LOCAL.value: LocalStorageAdapter,
    StorageBackendType.S3.value: S3StorageAdapter,
    StorageBackendType.GCS.value: GCSStorageAdapter,
    StorageBackendType.AZURE.value: AzureStorageAdapter,
    StorageBackendType.NFS.value: NFSStorageAdapter,
    StorageBackendType.TAPE.value: TapeStorageAdapter,
}


def register_adapter(backend_type: str, adapter_class: Type[StorageAdapter]) -> None:
    if not backend_type or not isinstance(adapter_class, type) or not issubclass(adapter_class, StorageAdapter):
        raise StorageBackendConfigError("Adapter must be a StorageAdapter subclass and backend_type must be provided.")
    ADAPTER_REGISTRY[backend_type] = adapter_class


def get_adapter_class(backend_type: str) -> Type[StorageAdapter]:
    adapter = ADAPTER_REGISTRY.get(backend_type)
    if adapter is None:
        raise StorageAdapterNotImplementedError(f"No adapter registered for backend type '{backend_type}'.")
    return adapter


def build_adapter(backend_type: str, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> StorageAdapter:
    adapter_class = get_adapter_class(backend_type)
    return adapter_class(backend=backend, uri=uri, credentials=credentials or {}, options=options or {})


def build_adapter_for_backend(backend: Any) -> StorageAdapter:
    if backend is None:
        raise StorageBackendNotFoundError("Storage backend instance is required.")
    credentials = getattr(backend, "credentials", None) or {}
    options = getattr(backend, "options", None) or {}
    return build_adapter(getattr(backend, "backend_type", ""), backend=backend, uri=getattr(backend, "uri", ""), credentials=credentials, options=options)


def supported_backend_types() -> list[str]:
    return sorted(ADAPTER_REGISTRY.keys())


def adapter_available(backend_type: str) -> bool:
    return backend_type in ADAPTER_REGISTRY