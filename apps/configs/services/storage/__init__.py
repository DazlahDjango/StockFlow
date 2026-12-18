from apps.configs.services.storage.azure import AzureStorageAdapter
from apps.configs.services.storage.base import StorageAdapter, StorageHealthResult, StorageObject, StorageStat
from apps.configs.services.storage.factory import ADAPTER_REGISTRY, adapter_available, build_adapter, build_adapter_for_backend, get_adapter_class, register_adapter, supported_backend_types
from apps.configs.services.storage.gcs import GCSStorageAdapter
from apps.configs.services.storage.local import LocalStorageAdapter
from apps.configs.services.storage.nfs import NFSStorageAdapter
from apps.configs.services.storage.s3 import S3StorageAdapter
from apps.configs.services.storage.tape import TapeStorageAdapter

__all__ = [
    "StorageAdapter",
    "StorageObject",
    "StorageStat",
    "StorageHealthResult",
    "LocalStorageAdapter",
    "S3StorageAdapter",
    "GCSStorageAdapter",
    "AzureStorageAdapter",
    "NFSStorageAdapter",
    "TapeStorageAdapter",
    "ADAPTER_REGISTRY",
    "register_adapter",
    "get_adapter_class",
    "build_adapter",
    "build_adapter_for_backend",
    "supported_backend_types",
    "adapter_available",
]