from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any, BinaryIO, Iterator


@dataclass(frozen=True)
class StorageObject:
    key: str
    size_bytes: int = 0
    checksum: str = ""
    last_modified: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StorageStat:
    key: str
    size_bytes: int = 0
    checksum: str = ""
    exists: bool = False
    last_modified: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StorageHealthResult:
    healthy: bool
    latency_ms: int = 0
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)


class StorageAdapter(abc.ABC):
    backend_type: str = ""

    def __init__(self, *, backend: Any = None, uri: str = "", credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        self.backend = backend
        self.uri = uri
        self.credentials = credentials or {}
        self.options = options or {}

    @abc.abstractmethod
    def put(self, key: str, data: bytes | BinaryIO, *, checksum: str | None = None, metadata: dict[str, Any] | None = None) -> StorageObject:
        raise NotImplementedError

    @abc.abstractmethod
    def get(self, key: str) -> bytes:
        raise NotImplementedError

    @abc.abstractmethod
    def open_stream(self, key: str, *, chunk_size: int = 1048576) -> Iterator[bytes]:
        raise NotImplementedError

    @abc.abstractmethod
    def delete(self, key: str) -> bool:
        raise NotImplementedError

    @abc.abstractmethod
    def exists(self, key: str) -> bool:
        raise NotImplementedError

    @abc.abstractmethod
    def stat(self, key: str) -> StorageStat:
        raise NotImplementedError

    @abc.abstractmethod
    def list_objects(self, *, prefix: str = "", limit: int = 1000) -> list[StorageObject]:
        raise NotImplementedError

    @abc.abstractmethod
    def verify_checksum(self, key: str, *, expected_checksum: str, algorithm: str = "sha256") -> bool:
        raise NotImplementedError

    def health_check(self) -> StorageHealthResult:
        try:
            self.list_objects(limit=1)
            return StorageHealthResult(healthy=True, message="ok")
        except Exception as exc:
            return StorageHealthResult(healthy=False, message=str(exc))

    def supports_streaming(self) -> bool:
        return False

    def supports_append(self) -> bool:
        return False

    def supports_snapshot(self) -> bool:
        return False

    def describe(self) -> dict[str, Any]:
        return {"backend_type": self.backend_type, "uri": self.uri, "streaming": self.supports_streaming(), "append": self.supports_append(), "snapshot": self.supports_snapshot(), "options": dict(self.options)}