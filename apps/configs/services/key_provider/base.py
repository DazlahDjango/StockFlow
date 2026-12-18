from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class GeneratedKey:
    key_id: str
    material: bytes = b""
    algorithm: str = ""
    provider: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class WrappedKey:
    wrapped_material: str
    key_check_value: str
    algorithm: str = ""
    provider: str = ""
    key_id: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class KeyProviderHealth:
    healthy: bool
    latency_ms: int = 0
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)


class KeyProvider(abc.ABC):
    provider_type: str = ""

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        self.config = config
        self.credentials = credentials or {}
        self.options = options or {}

    @abc.abstractmethod
    def generate_key(self, *, algorithm: str = "aes_256_gcm", purpose: str = "") -> GeneratedKey:
        raise NotImplementedError

    @abc.abstractmethod
    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = "aes_256_gcm") -> WrappedKey:
        raise NotImplementedError

    @abc.abstractmethod
    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = "aes_256_gcm") -> bytes:
        raise NotImplementedError

    @abc.abstractmethod
    def rotate(self, *, key_id: str, algorithm: str = "aes_256_gcm") -> GeneratedKey:
        raise NotImplementedError

    @abc.abstractmethod
    def destroy(self, *, key_id: str) -> bool:
        raise NotImplementedError

    @abc.abstractmethod
    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        raise NotImplementedError

    def health_check(self) -> KeyProviderHealth:
        try:
            probe = self.generate_key(algorithm="aes_256_gcm", purpose="health")
            self.destroy(key_id=probe.key_id)
            return KeyProviderHealth(healthy=True, message="ok")
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc))

    def supports_envelope(self) -> bool:
        return True

    def supports_external_rotation(self) -> bool:
        return False

    def supports_hardware_backing(self) -> bool:
        return False

    def describe(self) -> dict[str, Any]:
        return {"provider_type": self.provider_type, "envelope": self.supports_envelope(), "external_rotation": self.supports_external_rotation(), "hardware_backed": self.supports_hardware_backing(), "options": dict(self.options)}