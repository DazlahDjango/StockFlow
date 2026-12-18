from __future__ import annotations

import base64
from typing import Any

from apps.configs.constants import KeyAlgorithm
from apps.configs.exceptions import DecryptionError, KeyNotFoundError, KeyProviderConfigError, KeyProviderUnavailableError
from apps.configs.services.key_provider.base import GeneratedKey, KeyProvider, KeyProviderHealth, WrappedKey
from apps.configs.utils import compute_checksum


class AWSKMSKeyProvider(KeyProvider):
    provider_type = "aws_kms"

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(config=config, credentials=credentials, options=options)
        self.region = (credentials or {}).get("region") or (options or {}).get("region") or "us-east-1"
        self.key_id_default = (credentials or {}).get("key_id") or (options or {}).get("key_id") or ""
        self.access_key = (credentials or {}).get("access_key") or (options or {}).get("access_key") or ""
        self.secret_key = (credentials or {}).get("secret_key") or (options or {}).get("secret_key") or ""
        self._client = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        try:
            import boto3
        except Exception as exc:
            raise KeyProviderUnavailableError(f"boto3 is required for AWS KMS: {exc}.") from exc
        kwargs: dict[str, Any] = {"region_name": self.region}
        if self.access_key and self.secret_key:
            kwargs["aws_access_key_id"] = self.access_key
            kwargs["aws_secret_access_key"] = self.secret_key
        self._client = boto3.client("kms", **kwargs)
        return self._client

    def _resolve_key_id(self, key_id: str) -> str:
        return key_id or self.key_id_default

    def generate_key(self, *, algorithm: str = KeyAlgorithm.AES_256_GCM.value, purpose: str = "") -> GeneratedKey:
        client = self._get_client()
        spec = "AES_256" if algorithm == KeyAlgorithm.AES_256_GCM.value else "SYMMETRIC_DEFAULT"
        try:
            response = client.create_key(Description=purpose or "stockflow", KeyUsage="ENCRYPT_DECRYPT", KeySpec=spec)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"AWS KMS create_key failed: {exc}.") from exc
        key_id = response["KeyMetadata"]["KeyId"]
        return GeneratedKey(key_id=key_id, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"purpose": purpose, "kms_key_id": key_id})

    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> WrappedKey:
        client = self._get_client()
        target_key = self._resolve_key_id(kek_key_id)
        if not target_key:
            raise KeyProviderConfigError("AWS KMS wrap requires a key id.")
        try:
            response = client.encrypt(KeyId=target_key, Plaintext=bytes(key_material), EncryptionAlgorithm="SYMMETRIC_DEFAULT")
        except Exception as exc:
            raise KeyProviderUnavailableError(f"AWS KMS encrypt failed: {exc}.") from exc
        wrapped = base64.b64encode(response["CiphertextBlob"]).decode("utf-8")
        check_value = compute_checksum(bytes(key_material))[:8]
        return WrappedKey(wrapped_material=wrapped, key_check_value=check_value, algorithm=algorithm, provider=self.provider_type, key_id=target_key, metadata={"kek_key_id": target_key})

    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> bytes:
        client = self._get_client()
        try:
            payload = base64.b64decode(wrapped_material.encode("utf-8"))
        except Exception as exc:
            raise DecryptionError(f"AWS KMS wrapped material is not valid base64: {exc}.") from exc
        try:
            response = client.decrypt(CiphertextBlob=payload, EncryptionAlgorithm="SYMMETRIC_DEFAULT")
        except Exception as exc:
            raise DecryptionError(f"AWS KMS decrypt failed: {exc}.") from exc
        return response["Plaintext"]

    def rotate(self, *, key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> GeneratedKey:
        client = self._get_client()
        try:
            client.enable_key_rotation(KeyId=key_id)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"AWS KMS enable_key_rotation failed: {exc}.") from exc
        return GeneratedKey(key_id=key_id, material=b"", algorithm=algorithm, provider=self.provider_type, metadata={"rotated": True})

    def destroy(self, *, key_id: str) -> bool:
        client = self._get_client()
        try:
            client.schedule_key_deletion(KeyId=key_id, PendingWindowInDays=7)
        except Exception as exc:
            raise KeyProviderUnavailableError(f"AWS KMS schedule_key_deletion failed: {exc}.") from exc
        return True

    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        client = self._get_client()
        try:
            response = client.describe_key(KeyId=key_id)
        except Exception as exc:
            if "NotFound" in str(exc):
                raise KeyNotFoundError(f"AWS KMS key '{key_id}' not found.") from exc
            raise KeyProviderUnavailableError(f"AWS KMS describe_key failed: {exc}.") from exc
        metadata = response.get("KeyMetadata", {})
        return {"key_id": key_id, "algorithm": KeyAlgorithm.AES_256_GCM.value, "provider": self.provider_type, "enabled": metadata.get("Enabled", False), "hardware_backed": False, "description": metadata.get("Description", "")}

    def health_check(self) -> KeyProviderHealth:
        client = self._get_client()
        try:
            client.list_keys(Limit=1)
            return KeyProviderHealth(healthy=True, message="ok", details={"region": self.region})
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc), details={"region": self.region})

    def supports_external_rotation(self) -> bool:
        return True

    def supports_hardware_backing(self) -> bool:
        return False