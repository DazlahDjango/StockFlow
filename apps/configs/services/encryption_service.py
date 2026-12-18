from __future__ import annotations

import base64
import secrets
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, KeyAlgorithm, KeyPurpose, KeyRotationTrigger, KeyStatus
from apps.configs.exceptions import DecryptionError, EncryptionError, KeyCompromisedError, KeyExpiredError, KeyNotFoundError, KeyNotUsableError, KeyProviderConfigError, KeyProviderNotFoundError, KeyRotationError, KeyVersionNotFoundError
from apps.configs.managers.encryption import EncryptionKeyManager, KeyProviderConfigManager, KeyRotationManager, KeyVersionManager
from apps.configs.services.audit import emit_success
from apps.configs.services.key_provider import build_provider_for_config
from apps.configs.utils import compute_checksum, generate_key_check_value, now


def create_key(*, name: str, purpose: str, actor: ConfigsActor, algorithm: str = KeyAlgorithm.AES_256_GCM.value, provider_config_id: int | None = None, tenant_id: str = "", expires_at: Any = None, next_rotation_at: Any = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.KEY_CREATED.value)
    provider_config = _resolve_provider_config(provider_config_id=provider_config_id, purpose=purpose, tenant_id=tenant_id)
    provider = build_provider_for_config(provider_config)
    with transaction.atomic():
        key = EncryptionKeyManager().create(name=name, purpose=purpose, algorithm=algorithm, status=KeyStatus.ACTIVE.value, provider_config=provider_config, tenant_id=tenant_id, expires_at=expires_at or now() + timezone.timedelta(days=ConfigDefaults.KEY_DEFAULT_EXPIRY_DAYS), next_rotation_at=next_rotation_at or now() + timezone.timedelta(days=ConfigDefaults.KEY_DEFAULT_ROTATION_DAYS))
        generated = provider.generate_key(algorithm=algorithm, purpose=purpose)
        wrapped = provider.wrap(key_material=generated.material, kek_key_id=generated.key_id or str(key.id), algorithm=algorithm)
        KeyVersionManager().create_version(encryption_key_id=key.id, wrapped_material=wrapped.wrapped_material, key_check_value=wrapped.key_check_value, defaults={"is_active": True})
    emit_success(actor=actor, action=AuditAction.KEY_CREATED.value, target_type="encryption_key", target_id=str(key.id), parameters={"name": name, "purpose": purpose, "algorithm": algorithm, "provider_config_id": provider_config.id})
    return {"key_id": key.id, "name": name, "purpose": purpose, "algorithm": algorithm, "provider_config_id": provider_config.id}


def _resolve_provider_config(*, provider_config_id: int | None, purpose: str, tenant_id: str = "") -> Any:
    manager = KeyProviderConfigManager()
    if provider_config_id is not None:
        provider_config = manager.filter(id=provider_config_id).first()
        if provider_config is None:
            raise KeyProviderNotFoundError(f"Key provider config {provider_config_id} not found.")
        return provider_config
    provider_config = manager.active_provider()
    if provider_config is None:
        raise KeyProviderNotFoundError("No active key provider is configured.")
    return provider_config


def rotate_key(*, key_id: int, actor: ConfigsActor, trigger: str = KeyRotationTrigger.MANUAL.value) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.KEY_ROTATED.value)
    key = EncryptionKeyManager().filter(id=key_id).first()
    if key is None:
        raise KeyNotFoundError(f"Key {key_id} not found.")
    if key.status == KeyStatus.COMPROMISED.value:
        raise KeyCompromisedError(f"Key {key_id} is compromised and cannot be rotated.")
    provider = build_provider_for_config(key.provider_config) if key.provider_config else None
    if provider is None:
        raise KeyProviderNotFoundError("No provider configured for this key.")
    rotation = KeyRotationManager().start_rotation(encryption_key_id=key.id, trigger=trigger, defaults={})
    try:
        EncryptionKeyManager().mark_rotating(key.id)
        new_generated = provider.rotate(key_id=key.external_key_id or str(key.id), algorithm=key.algorithm)
        wrapped = provider.wrap(key_material=new_generated.material or secrets.token_bytes(32), kek_key_id=new_generated.key_id or str(key.id), algorithm=key.algorithm)
        with transaction.atomic():
            version = KeyVersionManager().create_version(encryption_key_id=key.id, wrapped_material=wrapped.wrapped_material, key_check_value=wrapped.key_check_value, defaults={"is_active": True})
            KeyVersionManager().activate_version(version.id)
            KeyVersionManager().retire_older_versions(key.id, keep_last=ConfigDefaults.KEY_MAX_VERSIONS_RETAINED)
            EncryptionKeyManager().mark_active(key.id)
            EncryptionKeyManager().schedule_rotation(key.id, next_rotation_at=now() + timezone.timedelta(days=ConfigDefaults.KEY_DEFAULT_ROTATION_DAYS))
        KeyRotationManager().complete_rotation(rotation.id, new_version_id=version.id, rewrap_required=False)
        emit_success(actor=actor, action=AuditAction.KEY_ROTATED.value, target_type="encryption_key", target_id=str(key.id), parameters={"trigger": trigger, "new_version_id": version.id})
        return {"key_id": key.id, "new_version_id": version.id, "trigger": trigger}
    except Exception as exc:
        KeyRotationManager().fail_rotation(rotation.id, error=str(exc))
        EncryptionKeyManager().mark_active(key.id)
        raise KeyRotationError(f"Key rotation failed: {exc}.") from exc


def rotate_due_keys(*, actor: ConfigsActor | None = None) -> list[dict[str, Any]]:
    manager = EncryptionKeyManager()
    results: list[dict[str, Any]] = []
    for key in manager.needs_rotation():
        try:
            results.append(rotate_key(key_id=key.id, actor=actor, trigger=KeyRotationTrigger.SCHEDULED.value) if actor else _rotate_system(key=key))
        except Exception as exc:
            results.append({"key_id": key.id, "error": str(exc)})
    return results


def _rotate_system(*, key: Any) -> dict[str, Any]:
    from apps.configs.access.actor import ConfigsActor

    return rotate_key(key_id=key.id, actor=ConfigsActor.system(), trigger=KeyRotationTrigger.SCHEDULED.value)

def compromise_key(*, key_id: int, reason: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.KEY_COMPROMISED.value)
    key = EncryptionKeyManager().filter(id=key_id).first()
    if key is None:
        raise KeyNotFoundError(f"Key {key_id} not found.")
    EncryptionKeyManager().mark_compromised(key_id, reason=reason)
    KeyVersionManager().by_key(key_id).active().update(is_compromised=True, is_active=False)
    emit_success(actor=actor, action=AuditAction.KEY_COMPROMISED.value, target_type="encryption_key", target_id=str(key_id), parameters={"reason": reason})
    return {"key_id": key_id, "status": KeyStatus.COMPROMISED.value}


def retire_key(*, key_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.KEY_RETIRED.value)
    key = EncryptionKeyManager().filter(id=key_id).first()
    if key is None:
        raise KeyNotFoundError(f"Key {key_id} not found.")
    EncryptionKeyManager().mark_retired(key_id)
    emit_success(actor=actor, action=AuditAction.KEY_RETIRED.value, target_type="encryption_key", target_id=str(key_id), parameters={})
    return {"key_id": key_id, "status": KeyStatus.RETIRED.value}


def destroy_key(*, key_id: int, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.KEY_DESTROYED.value)
    key = EncryptionKeyManager().filter(id=key_id).first()
    if key is None:
        raise KeyNotFoundError(f"Key {key_id} not found.")
    if key.is_usable():
        raise KeyNotUsableError(f"Key {key_id} must be retired before destruction.")
    EncryptionKeyManager().mark_destroyed(key_id)
    emit_success(actor=actor, action=AuditAction.KEY_DESTROYED.value, target_type="encryption_key", target_id=str(key_id), parameters={})
    return {"key_id": key_id, "status": KeyStatus.DESTROYED.value}


def wrap_secret(*, plaintext: str | bytes, purpose: str, tenant_id: str = "", actor: ConfigsActor | None = None) -> dict[str, Any]:
    key = EncryptionKeyManager().resolve_active_for_purpose(purpose=purpose, tenant_id=tenant_id or None)
    if key is None:
        raise KeyNotFoundError(f"No active key for purpose '{purpose}'.")
    if key.is_compromised():
        raise KeyCompromisedError("Key is compromised.")
    version = KeyVersionManager().active_for_key(key.id)
    if version is None:
        raise KeyVersionNotFoundError(f"No active version for key {key.id}.")
    provider = build_provider_for_config(key.provider_config) if key.provider_config else None
    if provider is None:
        raise KeyProviderNotFoundError("No provider configured.")
    payload = plaintext.encode("utf-8") if isinstance(plaintext, str) else bytes(plaintext)
    dek = secrets.token_bytes(32)
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    aes = AESGCM(dek)
    nonce = secrets.token_bytes(12)
    ciphertext = aes.encrypt(nonce, payload, None)
    wrapped_dek = provider.wrap(key_material=dek, kek_key_id=version.wrapped_material[:32] if False else key.external_key_id or str(key.id), algorithm=key.algorithm)
    blob = {"v": 1, "alg": key.algorithm, "nonce": base64.b64encode(nonce).decode("utf-8"), "ciphertext": base64.b64encode(ciphertext).decode("utf-8"), "wrapped_dek": wrapped_dek.wrapped_material, "key_id": key.id, "key_version_id": version.id}
    return {"blob": blob, "key_id": key.id, "version_id": version.id}


def unwrap_secret(*, blob: dict[str, Any], actor: ConfigsActor | None = None) -> bytes:
    key_id = blob.get("key_id")
    key = EncryptionKeyManager().filter(id=key_id).first()
    if key is None:
        raise KeyNotFoundError(f"Key {key_id} not found.")
    if key.is_compromised():
        raise KeyCompromisedError("Key is compromised.")
    provider = build_provider_for_config(key.provider_config) if key.provider_config else None
    if provider is None:
        raise KeyProviderNotFoundError("No provider configured.")
    try:
        dek = provider.unwrap(wrapped_material=blob["wrapped_dek"], kek_key_id=key.external_key_id or str(key.id), algorithm=key.algorithm)
    except Exception as exc:
        raise DecryptionError(f"Unwrap failed: {exc}.") from exc
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    aes = AESGCM(dek)
    nonce = base64.b64decode(blob["nonce"])
    ciphertext = base64.b64decode(blob["ciphertext"])
    return aes.decrypt(nonce, ciphertext, None)


def list_keys(*, purpose: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    manager = EncryptionKeyManager()
    queryset = manager.ordered_by_purpose()
    if purpose:
        queryset = queryset.by_purpose(purpose)
    if status:
        queryset = queryset.filter(status=status)
    return [_serialize_key(key) for key in queryset]


def _serialize_key(key: Any) -> dict[str, Any]:
    return {"id": key.id, "name": key.name, "purpose": key.purpose, "algorithm": key.algorithm, "status": key.status, "provider_config_id": key.provider_config_id, "tenant_id": key.tenant_id, "expires_at": key.expires_at.isoformat() if key.expires_at else None, "next_rotation_at": key.next_rotation_at.isoformat() if key.next_rotation_at else None}


def key_versions(*, key_id: int) -> list[dict[str, Any]]:
    return [{"id": version.id, "version_number": version.version_number, "is_active": version.is_active, "is_compromised": version.is_compromised, "retired_at": version.retired_at.isoformat() if version.retired_at else None} for version in KeyVersionManager().by_key(key_id).ordered_by_version_desc()]


def key_rotation_history(*, key_id: int) -> list[dict[str, Any]]:
    return [{"id": rotation.id, "trigger": rotation.trigger, "status": rotation.status, "started_at": rotation.started_at.isoformat() if rotation.started_at else None, "completed_at": rotation.completed_at.isoformat() if rotation.completed_at else None} for rotation in KeyRotationManager().by_key(key_id).ordered_newest()]


def key_health() -> dict[str, Any]:
    manager = EncryptionKeyManager()
    return {"total": manager.count(), "compromised": manager.compromised().count(), "expiring_soon": manager.expiring_within_days(30).count(), "rotation_due": manager.rotation_due().count()}


def expired_keys() -> list[dict[str, Any]]:
    return [_serialize_key(key) for key in EncryptionKeyManager().expired()]


def due_rotation_keys() -> list[dict[str, Any]]:
    return [_serialize_key(key) for key in EncryptionKeyManager().rotation_due()]


def resolve_key_for_purpose(*, purpose: str, tenant_id: str | None = None) -> Any:
    return EncryptionKeyManager().resolve_active_for_purpose(purpose=purpose, tenant_id=tenant_id)