from __future__ import annotations

import base64
from typing import Any

from apps.configs.constants import KeyAlgorithm
from apps.configs.exceptions import DecryptionError, KeyNotFoundError, KeyProviderConfigError, KeyProviderUnavailableError
from apps.configs.services.key_provider.base import GeneratedKey, KeyProvider, KeyProviderHealth, WrappedKey
from apps.configs.utils import compute_checksum


class AzureKeyVaultKeyProvider(KeyProvider):
    provider_type = "azure_kv"

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(config=config, credentials=credentials, options=options)
        self.vault_url = (credentials or {}).get("vault_url") or (options or {}).get("vault_url") or ""
        self.tenant_id = (credentials or {}).get("tenant_id") or (options or {}).get("tenant_id") or ""
        self.client_id = (credentials or {}).get("client_id") or (options or {}).get("client_id") or ""
        self.client_secret = (credentials or {}).get("client_secret") or (options or {}).get("client_secret") or ""
        self.default_key_name = (credentials or {}).get("key_name") or (options or {}).get("key_name") or ""
        self._client = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            from azure.keyvault.keys import KeyClient
            from azure.identity import ClientSecretCredential
        except Exception as exc:
            raise KeyProviderUnavailableError(f"azure-keyvault-keys and azure-identity are required: {exc}.") from exc
        if not self.vault_url:
            raise KeyProviderConfigError("Azure Key Vault requires vault_url.")
        if self.tenant_id and self.client_id and self.client_secret:
            credential = ClientSecretCredential(tenant_id=self.tenant_id, client_id=self.client_id, client_secret=self.client_secret)
        else:
            try:
                from azure.identity import DefaultAzureCredential

                credential = DefaultAzureCredential()
            except Exception as exc:
                raise KeyProviderUnavailableError(f"Azure credentials are not configured: {exc}.") from exc
        self._client = KeyClient(vault_url=self.vault_url, credential=credential)
        return self._client

    def _wrap_client(self) -> Any:
        try:
            from azure.keyvault.keys.crypto import CryptographyClient
        except Exception as exc:
            raise KeyProviderUnavailableError(f"azure-keyvault-keys crypto is required: {exc}.") from exc
        return CryptographyClient

    def _resolve_key_name(self, key_name: str) -> str:
        return key_name or self.default_key_name

    def generate_key(self, *, algorithm: str = KeyAlgorithm.AES_256_GCM.value, purpose: str = "") -> GeneratedKey:
        client = self._get_client()
        key_name = purpose or self.default_key_name or "stockflow"
        try:
            from azure.keyvault.keys import KeyType

            key = client.create_rsa_key(name=key_name)
        except Exception:
            try:
                from azure.keyvault.keys import KeyType

                key = client.create_key(name=key_name, key_type=KeyType.rsa)
            except Exception as exc:
                raise KeyProviderUnavailableError(f"Azure Key Vault create_key failed: {exc}.") from exc
        return GeneratedKey(key_id=key.id, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"key_name": key.name})

    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> WrappedKey:
        client = self._get_client()
        CryptographyClient = self._wrap_client()
        key_name = self._resolve_key_name(kek_key_id)
        if not key_name:
            raise KeyProviderConfigError("Azure Key Vault wrap requires a key name.")
        try:
            key = client.get_key(key_name)
            crypto_client = CryptographyClient(key.id, client.credential)
            result = crypto_client.wrap_key(algorithm="RSA-OAEP-256", key=bytes(key_material))
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Azure Key Vault wrap_key failed: {exc}.") from exc
        wrapped = base64.b64encode(result.encrypted_key).decode("utf-8")
        check_value = compute_checksum(bytes(key_material))[:8]
        return WrappedKey(wrapped_material=wrapped, key_check_value=check_value, algorithm=algorithm, provider=self.provider_type, key_id=key.id, metadata={"key_name": key_name})

    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> bytes:
        client = self._get_client()
        CryptographyClient = self._wrap_client()
        key_name = self._resolve_key_name(kek_key_id)
        if not key_name:
            raise KeyProviderConfigError("Azure Key Vault unwrap requires a key name.")
        try:
            payload = base64.b64decode(wrapped_material.encode("utf-8"))
        except Exception as exc:
            raise DecryptionError(f"Azure Key Vault wrapped material is not valid base64: {exc}.") from exc
        try:
            key = client.get_key(key_name)
            crypto_client = CryptographyClient(key.id, client.credential)
            result = crypto_client.unwrap_key(algorithm="RSA-OAEP-256", encrypted_key=payload)
        except Exception as exc:
            raise DecryptionError(f"Azure Key Vault unwrap_key failed: {exc}.") from exc
        return result.key

    def rotate(self, *, key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> GeneratedKey:
        client = self._get_client()
        try:
            key = client.get_key(key_id)
            rotated = client.rotate_key(name=key.name)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Azure Key Vault rotate_key failed: {exc}.") from exc
        return GeneratedKey(key_id=rotated.id, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"rotated_from": key_id})

    def destroy(self, *, key_id: str) -> bool:
        client = self._get_client()
        try:
            client.begin_delete_key(name=key_id).result()
        except Exception as exc:
            raise KeyProviderUnavailableError(f"Azure Key Vault delete_key failed: {exc}.") from exc
        return True

    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            key = client.get_key(key_id)
        except Exception as exc:
            if "NotFound" in str(exc) or "not found" in str(exc).lower():
                raise KeyNotFoundError(f"Azure Key Vault key '{key_id}' not found.") from exc
            raise KeyProviderUnavailableError(f"Azure Key Vault get_key failed: {exc}.") from exc
        return {"key_id": key.id, "algorithm": KeyAlgorithm.AES_256_GCM.value, "provider": self.provider_type, "key_name": key.name, "hardware_backed": False}

    def health_check(self) -> KeyProviderHealth:
        try:
            client = self._get_client()
            keys = list(client.list_properties_of_keys())
            return KeyProviderHealth(healthy=True, message="ok", details={"vault_url": self.vault_url, "key_count": len(keys)})
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc), details={"vault_url": self.vault_url})

    def supports_external_rotation(self) -> bool:
        return True

    def supports_hardware_backing(self) -> bool:
        return False