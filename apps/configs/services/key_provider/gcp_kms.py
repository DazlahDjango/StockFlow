from __future__ import annotations

import base64
from typing import Any

from apps.configs.constants import KeyAlgorithm
from apps.configs.exceptions import DecryptionError, KeyNotFoundError, KeyProviderConfigError, KeyProviderUnavailableError
from apps.configs.services.key_provider.base import GeneratedKey, KeyProvider, KeyProviderHealth, WrappedKey
from apps.configs.utils import compute_checksum


class GCPKMSKeyProvider(KeyProvider):
    provider_type = "gcp_kms"

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(config=config, credentials=credentials, options=options)
        self.project = (credentials or {}).get("project") or (options or {}).get("project") or ""
        self.location = (credentials or {}).get("location") or (options or {}).get("location") or "global"
        self.key_ring = (credentials or {}).get("key_ring") or (options or {}).get("key_ring") or "stockflow"
        self.credentials_path = (credentials or {}).get("credentials_path") or (options or {}).get("credentials_path") or ""
        self._client = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            from google.cloud import kms
        except Exception as exc:
            raise KeyProviderUnavailableError(f"google-cloud-kms is required: {exc}.") from exc
        if self.credentials_path:
            self._client = kms.KeyManagementServiceClient.from_service_account_json(self.credentials_path)
        else:
            self._client = kms.KeyManagementServiceClient()
        return self._client

    def _key_ring_path(self) -> str:
        if not self.project:
            raise KeyProviderConfigError("GCP KMS requires a project.")
        return f"projects/{self.project}/locations/{self.location}/keyRings/{self.key_ring}"

    def _crypto_key_path(self, key_id: str) -> str:
        if not key_id:
            raise KeyProviderConfigError("GCP KMS requires a key id.")
        if key_id.startswith("projects/"):
            return key_id
        return f"{self._key_ring_path()}/cryptoKeys/{key_id}"

    def generate_key(self, *, algorithm: str = KeyAlgorithm.AES_256_GCM.value, purpose: str = "") -> GeneratedKey:
        client = self._get_client()
        key_ring = self._key_ring_path()
        try:
            from google.cloud import kms
        except Exception as exc:
            raise KeyProviderUnavailableError(f"google-cloud-kms is required: {exc}.") from exc
        try:
            crypto_key = kms.CryptoKey(purpose=kms.CryptoKey.CryptoKeyPurpose.ENCRYPT_DECRYPT)
            created = client.create_crypto_key(request={"parent": key_ring, "crypto_key_id": purpose or "key", "crypto_key": crypto_key})
        except Exception as exc:
            raise KeyProviderUnavailableError(f"GCP KMS create_crypto_key failed: {exc}.") from exc
        return GeneratedKey(key_id=created.name, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"purpose": purpose})

    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> WrappedKey:
        client = self._get_client()
        key_path = self._crypto_key_path(kek_key_id)
        try:
            response = client.encrypt(request={"name": key_path, "plaintext": bytes(key_material)})
        except Exception as exc:
            raise KeyProviderUnavailableError(f"GCP KMS encrypt failed: {exc}.") from exc
        wrapped = base64.b64encode(response.ciphertext).decode("utf-8")
        check_value = compute_checksum(bytes(key_material))[:8]
        return WrappedKey(wrapped_material=wrapped, key_check_value=check_value, algorithm=algorithm, provider=self.provider_type, key_id=key_path, metadata={"kek_key_id": key_path})

    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> bytes:
        client = self._get_client()
        key_path = self._crypto_key_path(kek_key_id)
        try:
            payload = base64.b64decode(wrapped_material.encode("utf-8"))
        except Exception as exc:
            raise DecryptionError(f"GCP KMS wrapped material is not valid base64: {exc}.") from exc
        try:
            response = client.decrypt(request={"name": key_path, "ciphertext": payload})
        except Exception as exc:
            raise DecryptionError(f"GCP KMS decrypt failed: {exc}.") from exc
        return response.plaintext

    def rotate(self, *, key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> GeneratedKey:
        client = self._get_client()
        key_path = self._crypto_key_path(key_id)
        try:
            from google.cloud import kms
        except Exception as exc:
            raise KeyProviderUnavailableError(f"google-cloud-kms is required: {exc}.") from exc
        try:
            new_version = client.create_crypto_key_version(request={"parent": key_path, "crypto_key_version": kms.CryptoKeyVersion()})
        except Exception as exc:
            raise KeyProviderUnavailableError(f"GCP KMS create_crypto_key_version failed: {exc}.") from exc
        return GeneratedKey(key_id=new_version.name, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"rotated_from": key_path})

    def destroy(self, *, key_id: str) -> bool:
        client = self._get_client()
        try:
            client.destroy_crypto_key_version(request={"name": key_id})
        except Exception as exc:
            raise KeyProviderUnavailableError(f"GCP KMS destroy failed: {exc}.") from exc
        return True

    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        client = self._get_client()
        key_path = self._crypto_key_path(key_id)
        try:
            response = client.get_crypto_key(request={"name": key_path})
        except Exception as exc:
            if "NotFound" in str(exc) or "not found" in str(exc).lower():
                raise KeyNotFoundError(f"GCP KMS key '{key_id}' not found.") from exc
            raise KeyProviderUnavailableError(f"GCP KMS get_crypto_key failed: {exc}.") from exc
        return {"key_id": key_path, "algorithm": KeyAlgorithm.AES_256_GCM.value, "provider": self.provider_type, "purpose": response.purpose.name, "hardware_backed": False}

    def health_check(self) -> KeyProviderHealth:
        try:
            client = self._get_client()
            key_ring = self._key_ring_path()
            client.list_crypto_keys(request={"parent": key_ring})
            return KeyProviderHealth(healthy=True, message="ok", details={"project": self.project, "location": self.location})
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc), details={"project": self.project, "location": self.location})

    def supports_external_rotation(self) -> bool:
        return True

    def supports_hardware_backing(self) -> bool:
        return False