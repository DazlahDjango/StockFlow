from __future__ import annotations

import base64
from typing import Any

from apps.configs.constants import KeyAlgorithm
from apps.configs.exceptions import DecryptionError, KeyNotFoundError, KeyProviderConfigError, KeyProviderUnavailableError
from apps.configs.services.key_provider.base import GeneratedKey, KeyProvider, KeyProviderHealth, WrappedKey
from apps.configs.utils import compute_checksum


class VaultKeyProvider(KeyProvider):
    provider_type = "vault"

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(config=config, credentials=credentials, options=options)
        self.vault_url = (credentials or {}).get("vault_url") or (options or {}).get("vault_url") or ""
        self.token = (credentials or {}).get("token") or (options or {}).get("token") or ""
        self.mount_point = (credentials or {}).get("mount_point") or (options or {}).get("mount_point") or "transit"
        self.namespace = (credentials or {}).get("namespace") or (options or {}).get("namespace") or ""
        self._client = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            import hvac
        except Exception as exc:
            raise KeyProviderUnavailableError(f"hvac is required for Vault: {exc}.") from exc
        if not self.vault_url:
            raise KeyProviderConfigError("Vault requires vault_url.")
        kwargs: dict[str, Any] = {"url": self.vault_url, "token": self.token or None}
        if self.namespace:
            kwargs["namespace"] = self.namespace
        self._client = hvac.Client(**kwargs)
        return self._client

    def _resolve_key_name(self, key_id: str) -> str:
        if not key_id:
            raise KeyProviderConfigError("Vault requires a key name.")
        return key_id

    def generate_key(self, *, algorithm: str = KeyAlgorithm.AES_256_GCM.value, purpose: str = "") -> GeneratedKey:
        client = self._get_client()
        key_name = purpose or "stockflow"
        try:
            client.secrets.transit.create_key(name=key_name, mount_point=self.mount_point)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Vault create_key failed: {exc}.") from exc
        return GeneratedKey(key_id=key_name, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"mount_point": self.mount_point, "purpose": purpose})

    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> WrappedKey:
        client = self._get_client()
        key_name = self._resolve_key_name(kek_key_id)
        encoded = base64.b64encode(bytes(key_material)).decode("utf-8")
        try:
            response = client.secrets.transit.encrypt_data(name=key_name, plaintext=encoded, mount_point=self.mount_point)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Vault encrypt failed: {exc}.") from exc
        wrapped = response["data"]["ciphertext"]
        check_value = compute_checksum(bytes(key_material))[:8]
        return WrappedKey(wrapped_material=wrapped, key_check_value=check_value, algorithm=algorithm, provider=self.provider_type, key_id=key_name, metadata={"kek_key_id": key_name})

    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> bytes:
        client = self._get_client()
        key_name = self._resolve_key_name(kek_key_id)
        try:
            response = client.secrets.transit.decrypt_data(name=key_name, ciphertext=wrapped_material, mount_point=self.mount_point)
            decoded = base64.b64decode(response["data"]["plaintext"].encode("utf-8"))
        except Exception as exc:
            raise DecryptionError(f"Vault decrypt failed: {exc}.") from exc
        return decoded

    def rotate(self, *, key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> GeneratedKey:
        client = self._get_client()
        key_name = self._resolve_key_name(key_id)
        try:
            client.secrets.transit.rotate_key(name=key_name, mount_point=self.mount_point)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Vault rotate_key failed: {exc}.") from exc
        return GeneratedKey(key_id=key_name, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"rotated": True, "mount_point": self.mount_point})

    def destroy(self, *, key_id: str) -> bool:
        client = self._get_client()
        key_name = self._resolve_key_name(key_id)
        try:
            client.secrets.transit.delete_key(name=key_name, mount_point=self.mount_point)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Vault delete_key failed: {exc}.") from exc
        return True

    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        client = self._get_client()
        key_name = self._resolve_key_name(key_id)
        try:
            response = client.secrets.transit.read_key(name=key_name, mount_point=self.mount_point)
        except Exception as exc:
            if "not found" in str(exc).lower():
                raise KeyNotFoundError(f"Vault key '{key_id}' not found.") from exc
            raise KeyProviderUnavailableError(f"Vault read_key failed: {exc}.") from exc
        data = response.get("data", {})
        return {"key_id": key_name, "algorithm": KeyAlgorithm.AES_256_GCM.value, "provider": self.provider_type, "latest_version": data.get("latest_version"), "hardware_backed": False}

    def health_check(self) -> KeyProviderHealth:
        try:
            client = self._get_client()
            client.sys.read_health_status(method="GET")
            return KeyProviderHealth(healthy=True, message="ok", details={"vault_url": self.vault_url, "mount_point": self.mount_point})
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc), details={"vault_url": self.vault_url})

    def supports_external_rotation(self) -> bool:
        return True

    def supports_hardware_backing(self) -> bool:
        return False