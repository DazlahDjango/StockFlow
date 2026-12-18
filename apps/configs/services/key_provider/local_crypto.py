from __future__ import annotations

import base64
import os
import secrets
from typing import Any

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305
from cryptography.fernet import Fernet, InvalidToken

from apps.configs.constants import ConfigDefaults, KeyAlgorithm
from apps.configs.exceptions import DecryptionError, EncryptionIntegrityError, KeyNotFoundError, KeyProviderConfigError, MasterKeyInsecureError, MasterKeyMissingError
from apps.configs.services.key_provider.base import GeneratedKey, KeyProvider, KeyProviderHealth, WrappedKey
from apps.configs.utils import compute_checksum, generate_key_check_value, read_local_master_key_from_env, read_local_master_key_from_file


class LocalCryptoKeyProvider(KeyProvider):
    provider_type = "local_crypto"

    def __init__(self, *, config: Any = None, credentials: dict[str, Any] | None = None, options: dict[str, Any] | None = None) -> None:
        super().__init__(config=config, credentials=credentials, options=options)
        self.master_key_material = self._load_master_key()
        self.master_key_id = (options or {}).get("master_key_id") or (credentials or {}).get("master_key_id") or "local-master"
        self._in_memory_keys: dict[str, dict[str, Any]] = {}

    def _load_master_key(self) -> bytes:
        from_env = os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_ENV)
        if from_env:
            try:
                material = base64.urlsafe_b64decode(from_env.encode("utf-8")) if self._looks_base64(from_env) else from_env.encode("utf-8")
            except Exception as exc:
                raise MasterKeyMissingError(f"Local master key env is invalid: {exc}.") from exc
            if len(material) < ConfigDefaults.LOCAL_MASTER_KEY_MIN_LENGTH:
                raise MasterKeyMissingError("Local master key is too short.")
            return material
        file_env = os.environ.get(ConfigDefaults.LOCAL_MASTER_KEY_FILE_ENV)
        if file_env:
            try:
                value = read_local_master_key_from_file()
            except Exception as exc:
                if "permissions" in str(exc).lower():
                    raise MasterKeyInsecureError(str(exc)) from exc
                raise MasterKeyMissingError(str(exc)) from exc
            return value.encode("utf-8")
        raise MasterKeyMissingError("Local master key is not configured. Set STOCKFLOW_MASTER_KEY or STOCKFLOW_MASTER_KEY_FILE.")

    def _looks_base64(self, value: str) -> bool:
        if not value:
            return False
        try:
            base64.urlsafe_b64decode(value.encode("utf-8"))
            return True
        except Exception:
            return False

    def _resolve_algorithm(self, algorithm: str) -> str:
        if algorithm in (KeyAlgorithm.AES_256_GCM.value, KeyAlgorithm.CHACHA20_POLY1305.value, KeyAlgorithm.FERNET.value):
            return algorithm
        raise KeyProviderConfigError(f"Unsupported local algorithm: {algorithm}.")

    def _material_for_algorithm(self, algorithm: str) -> bytes:
        if algorithm == KeyAlgorithm.AES_256_GCM.value:
            return AESGCM.generate_key(bit_length=256)
        if algorithm == KeyAlgorithm.CHACHA20_POLY1305.value:
            return ChaCha20Poly1305.generate_key()
        if algorithm == KeyAlgorithm.FERNET.value:
            return Fernet.generate_key()
        raise KeyProviderConfigError(f"Unsupported local algorithm: {algorithm}.")

    def _derive_master(self) -> bytes:
        return self.master_key_material[:32] if len(self.master_key_material) >= 32 else self.master_key_material.ljust(32, b"\x00")

    def _encrypt_with_master(self, plaintext: bytes) -> str:
        aes = AESGCM(self._derive_master())
        nonce = secrets.token_bytes(12)
        ciphertext = aes.encrypt(nonce, plaintext, None)
        return base64.urlsafe_b64encode(nonce + ciphertext).decode("utf-8")

    def _decrypt_with_master(self, wrapped: str) -> bytes:
        try:
            raw = base64.urlsafe_b64decode(wrapped.encode("utf-8"))
        except Exception as exc:
            raise DecryptionError(f"Wrapped material is not valid base64: {exc}.") from exc
        if len(raw) < 13:
            raise DecryptionError("Wrapped material is too short.")
        nonce, ciphertext = raw[:12], raw[12:]
        try:
            return AESGCM(self._derive_master()).decrypt(nonce, ciphertext, None)
        except InvalidTag as exc:
            raise EncryptionIntegrityError("Wrapped material failed authentication.") from exc

    def generate_key(self, *, algorithm: str = KeyAlgorithm.AES_256_GCM.value, purpose: str = "") -> GeneratedKey:
        resolved = self._resolve_algorithm(algorithm)
        material = self._material_for_algorithm(resolved)
        key_id = f"local-{purpose or 'key'}-{secrets.token_hex(8)}"
        self._in_memory_keys[key_id] = {"material": material, "algorithm": resolved, "purpose": purpose}
        check_value = compute_checksum(material)[: ConfigDefaults.KEY_CHECK_VALUE_LENGTH]
        return GeneratedKey(key_id=key_id, material=material, algorithm=resolved, provider=self.provider_type, metadata={"purpose": purpose, "key_check_value": check_value})

    def wrap(self, *, key_material: bytes, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> WrappedKey:
        if not isinstance(key_material, (bytes, bytearray)) or len(key_material) < ConfigDefaults.KEY_MIN_MATERIAL_BYTES:
            raise KeyProviderConfigError("Key material is too short to wrap.")
        resolved = self._resolve_algorithm(algorithm)
        wrapped_material = self._encrypt_with_master(bytes(key_material))
        check_value = compute_checksum(bytes(key_material))[: ConfigDefaults.KEY_CHECK_VALUE_LENGTH]
        return WrappedKey(wrapped_material=wrapped_material, key_check_value=check_value, algorithm=resolved, provider=self.provider_type, key_id=kek_key_id, metadata={"kek_key_id": kek_key_id})

    def unwrap(self, *, wrapped_material: str, kek_key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> bytes:
        if not wrapped_material:
            raise DecryptionError("Wrapped material is empty.")
        return self._decrypt_with_master(wrapped_material)

    def rotate(self, *, key_id: str, algorithm: str = KeyAlgorithm.AES_256_GCM.value) -> GeneratedKey:
        existing = self._in_memory_keys.get(key_id)
        purpose = existing.get("purpose", "") if existing else ""
        new_key = self.generate_key(algorithm=algorithm, purpose=purpose)
        self._in_memory_keys[key_id] = {"material": new_key.material, "algorithm": new_key.algorithm, "purpose": purpose, "previous_key_id": key_id}
        return new_key

    def destroy(self, *, key_id: str) -> bool:
        return self._in_memory_keys.pop(key_id, None) is not None

    def describe_key(self, *, key_id: str) -> dict[str, Any]:
        entry = self._in_memory_keys.get(key_id)
        if entry is None:
            raise KeyNotFoundError(f"Local key '{key_id}' not found in memory.")
        return {"key_id": key_id, "algorithm": entry["algorithm"], "purpose": entry.get("purpose", ""), "provider": self.provider_type, "hardware_backed": False}

    def health_check(self) -> KeyProviderHealth:
        try:
            probe = self.generate_key(algorithm=KeyAlgorithm.AES_256_GCM.value, purpose="health")
            wrapped = self.wrap(key_material=probe.material, kek_key_id=self.master_key_id)
            recovered = self.unwrap(wrapped_material=wrapped.wrapped_material, kek_key_id=self.master_key_id)
            if recovered != probe.material:
                return KeyProviderHealth(healthy=False, message="Round-trip verification failed.")
            self.destroy(key_id=probe.key_id)
            return KeyProviderHealth(healthy=True, message="ok", details={"master_key_id": self.master_key_id})
        except Exception as exc:
            return KeyProviderHealth(healthy=False, message=str(exc))

    def supports_external_rotation(self) -> bool:
        return False

    def supports_hardware_backing(self) -> bool:
        return False

    def describe(self) -> dict[str, Any]:
        payload = super().describe()
        payload["master_key_id"] = self.master_key_id
        payload["master_key_loaded"] = bool(self.master_key_material)
        return payload