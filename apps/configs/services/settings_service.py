from __future__ import annotations

from typing import Any

from django.utils import timezone

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ConfigDefaults, FeatureFlagRollout, SettingScope, SettingSource, SettingType
from apps.configs.exceptions import FeatureFlagNotFoundError, SettingDefinitionNotFoundError, SettingNotEditableError, SettingTypeMismatchError, SettingValidationError, SecretSettingAccessError
from apps.configs.managers.settings import FeatureFlagManager, PlatformSettingManager, SettingDefinitionManager
from apps.configs.services.audit import emit_success
from apps.configs.utils import compute_checksum, mask_secret, safe_json_dumps


def register_setting(*, key: str, setting_type: str, scope: str = SettingScope.PLATFORM.value, actor: ConfigsActor, default_value: Any = None, module_id: int | None = None, enum_values: list[str] | None = None, is_secret: bool = False, requires_restart: bool = False, editable_by: list[str] | None = None, description: str = "", validation_schema: dict[str, Any] | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.SETTING_CREATED.value)
    definition, created = SettingDefinitionManager().upsert_definition(key=key, defaults={"setting_type": setting_type, "scope": scope, "default_value": default_value, "module_id": module_id, "enum_values": enum_values or [], "is_secret": is_secret, "requires_restart": requires_restart, "editable_by": editable_by or [], "description": description, "validation_schema": validation_schema or {}})
    emit_success(actor=actor, action=AuditAction.SETTING_CREATED.value, target_type="setting_definition", target_id=str(definition.id), parameters={"key": key, "created": created})
    return _serialize_definition(definition)


def get_setting(*, key: str, tenant_id: str | None = None, actor: ConfigsActor | None = None) -> dict[str, Any]:
    resolved = PlatformSettingManager().resolve_effective(key, tenant_id=tenant_id)
    definition = SettingDefinitionManager().get_by_key(key)
    if definition is None:
        raise SettingDefinitionNotFoundError(f"Setting '{key}' does not exist.")
    value = resolved.get("value")
    if definition.is_secret and actor is not None and not actor.is_platform_superadmin:
        raise SecretSettingAccessError("Secret settings require platform superadmin access.")
    if definition.is_secret and isinstance(value, str):
        value = mask_secret(value)
    return {"key": key, "value": value, "source": resolved.get("source"), "type": definition.setting_type, "is_secret": definition.is_secret, "scope": definition.scope}


def set_setting(*, key: str, value: Any, actor: ConfigsActor, tenant_id: str | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.SETTING_UPDATED.value)
    definition = SettingDefinitionManager().get_by_key(key)
    if definition is None:
        raise SettingDefinitionNotFoundError(f"Setting '{key}' does not exist.")
    if not definition.is_editable_by(actor.actor_id) and not actor.is_platform_superadmin:
        raise SettingNotEditableError(f"Setting '{key}' is not editable by this actor.")
    _validate_value(definition=definition, value=value)
    value_hash = compute_checksum(safe_json_dumps(value).encode("utf-8")) if not definition.is_secret else compute_checksum(str(value).encode("utf-8"))
    stored_value = value
    setting = PlatformSettingManager().set_value(key=key, tenant_id=tenant_id, value=stored_value, value_hash=value_hash, actor_id=actor.actor_id)
    emit_success(actor=actor, action=AuditAction.SETTING_UPDATED.value, target_type="platform_setting", target_id=str(setting.id), parameters={"key": key, "tenant_id": tenant_id or "", "requires_restart": definition.requires_restart})
    return {"key": key, "value": mask_secret(value) if definition.is_secret and isinstance(value, str) else value, "source": "platform" if tenant_id is None else "tenant"}


def _validate_value(*, definition: Any, value: Any) -> None:
    from apps.configs.validators import validate_setting_value

    try:
        validate_setting_value(value, definition.setting_type, enum_values=definition.enum_values)
    except Exception as exc:
        raise SettingTypeMismatchError(f"Invalid value for setting '{definition.key}': {exc}.") from exc


def delete_setting_value(*, key: str, actor: ConfigsActor, tenant_id: str | None = None) -> int:
    assert_can_perform_action(actor, AuditAction.SETTING_DELETED.value)
    deleted = PlatformSettingManager().delete_for_key(key, tenant_id=tenant_id)
    emit_success(actor=actor, action=AuditAction.SETTING_DELETED.value, target_type="platform_setting", target_id=key, parameters={"key": key, "tenant_id": tenant_id or ""})
    return deleted


def list_setting_definitions(*, scope: str | None = None) -> list[dict[str, Any]]:
    manager = SettingDefinitionManager()
    queryset = manager.alive().enabled().not_deprecated().ordered_for_display()
    if scope:
        queryset = queryset.by_scope(scope)
    return [_serialize_definition(definition) for definition in queryset]


def effective_settings(*, tenant_id: str | None = None) -> dict[str, Any]:
    return PlatformSettingManager().all_effective_for_tenant(tenant_id=tenant_id)


def _serialize_definition(definition: Any) -> dict[str, Any]:
    return {"id": definition.id, "key": definition.key, "setting_type": definition.setting_type, "scope": definition.scope, "default_value": definition.default_value if not definition.is_secret else "***", "is_secret": definition.is_secret, "is_enabled": definition.is_enabled, "is_deprecated": definition.is_deprecated, "requires_restart": definition.requires_restart, "editable_by": definition.editable_by, "description": definition.description}


def create_flag(*, key: str, actor: ConfigsActor, rollout: str = FeatureFlagRollout.OFF.value, rollout_percentage: int = 0, is_enabled: bool = True, tenant_allowlist: list[str] | None = None, user_allowlist: list[str] | None = None, expires_at: Any = None, description: str = "") -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.FEATURE_FLAG_CREATED.value)
    if rollout not in FeatureFlagRollout.values():
        raise SettingValidationError(f"Invalid rollout: {rollout}.")
    flag = FeatureFlagManager().create(key=key, rollout=rollout, rollout_percentage=rollout_percentage, is_enabled=is_enabled, tenant_allowlist=tenant_allowlist or [], user_allowlist=user_allowlist or [], expires_at=expires_at, description=description)
    emit_success(actor=actor, action=AuditAction.FEATURE_FLAG_CREATED.value, target_type="feature_flag", target_id=str(flag.id), parameters={"key": key, "rollout": rollout})
    return _serialize_flag(flag)


def update_flag(*, key: str, actor: ConfigsActor, **fields: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.FEATURE_FLAG_UPDATED.value)
    manager = FeatureFlagManager()
    flag = manager.get_by_key(key)
    if flag is None:
        raise FeatureFlagNotFoundError(f"Feature flag '{key}' does not exist.")
    allowed = {"rollout", "rollout_percentage", "is_enabled", "tenant_allowlist", "user_allowlist", "expires_at", "description"}
    payload = {field: value for field, value in fields.items() if field in allowed}
    if payload:
        manager.filter(id=flag.id).update(**payload)
    emit_success(actor=actor, action=AuditAction.FEATURE_FLAG_UPDATED.value, target_type="feature_flag", target_id=str(flag.id), parameters={"key": key, "fields": list(payload.keys())})
    return _serialize_flag(manager.get_by_key(key))


def toggle_flag(*, key: str, actor: ConfigsActor, enabled: bool) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.FEATURE_FLAG_TOGGLED.value)
    manager = FeatureFlagManager()
    flag = manager.get_by_key(key)
    if flag is None:
        raise FeatureFlagNotFoundError(f"Feature flag '{key}' does not exist.")
    manager.filter(id=flag.id).update(is_enabled=enabled)
    emit_success(actor=actor, action=AuditAction.FEATURE_FLAG_TOGGLED.value, target_type="feature_flag", target_id=str(flag.id), parameters={"key": key, "enabled": enabled})
    return _serialize_flag(manager.get_by_key(key))


def is_feature_enabled(*, key: str, tenant_id: str | None = None, user_id: str | None = None) -> bool:
    return FeatureFlagManager().is_enabled(key=key, tenant_id=tenant_id, user_id=user_id)


def list_flags(*, enabled_only: bool = False) -> list[dict[str, Any]]:
    manager = FeatureFlagManager()
    queryset = manager.alive().ordered_by_key()
    if enabled_only:
        queryset = queryset.enabled()
    return [_serialize_flag(flag) for flag in queryset]


def _serialize_flag(flag: Any) -> dict[str, Any]:
    return {"id": flag.id, "key": flag.key, "rollout": flag.rollout, "rollout_percentage": flag.rollout_percentage, "is_enabled": flag.is_enabled, "tenant_allowlist": flag.tenant_allowlist, "user_allowlist": flag.user_allowlist, "expires_at": flag.expires_at.isoformat() if flag.expires_at else None, "description": flag.description}


def expire_flags() -> int:
    manager = FeatureFlagManager()
    expired = manager.expired()
    return expired.update(is_enabled=False)