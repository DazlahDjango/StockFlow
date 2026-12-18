from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.constants import AuditAction
from apps.configs.managers.settings import PlatformSettingManager, SettingDefinitionManager
from apps.configs.managers.registry import RegisteredModuleManager
from apps.configs.services.audit import emit_failure, emit_success
from apps.configs.services.database.migrations import list_pending_migrations, detect_migration_conflicts
from apps.configs.utils import now, safe_json_dumps


def scan_settings_drift() -> dict[str, Any]:
    definition_manager = SettingDefinitionManager()
    setting_manager = PlatformSettingManager()
    definitions = list(definition_manager.alive().enabled().not_deprecated().ordered_by_key())
    drifts: list[dict[str, Any]] = []
    for definition in definitions:
        platform_value = setting_manager.by_key(definition.key).platform_only().order_by("-updated_at", "-id").first()
        if platform_value is None and definition.default_value is not None:
            continue
        if platform_value is not None and definition.default_value is not None:
            if safe_json_dumps(platform_value.value) != safe_json_dumps(definition.default_value):
                drifts.append({"key": definition.key, "kind": "platform_differs_from_default", "platform_value": platform_value.value, "default_value": definition.default_value})
    return {"drift_count": len(drifts), "drifts": drifts}


def scan_registry_drift(*, installed_apps: list[str]) -> dict[str, Any]:
    manager = RegisteredModuleManager()
    registered = set(manager.values_list("app_label", flat=True))
    installed = set(installed_apps)
    return {"unregistered": sorted(installed - registered), "orphaned": sorted(registered - installed), "clean": installed == registered}


def scan_migration_drift() -> dict[str, Any]:
    pending = list_pending_migrations()
    conflicts = detect_migration_conflicts()
    return {"pending_migrations": pending, "pending_count": len(pending), "conflicts": conflicts, "clean": not pending and not conflicts}


def scan_all(*, installed_apps: list[str], actor: ConfigsActor | None = None) -> dict[str, Any]:
    result = {"settings": scan_settings_drift(), "registry": scan_registry_drift(installed_apps=installed_apps), "migrations": scan_migration_drift(), "scanned_at": now().isoformat()}
    result["clean"] = bool(result["settings"].get("drift_count", 0) == 0 and result["registry"].get("clean") and result["migrations"].get("clean"))
    if actor is not None and not result["clean"]:
        emit_failure(actor=actor, action=AuditAction.DRIFT_DETECTED.value, target_type="system", target_id="", parameters={"settings_drift": result["settings"].get("drift_count", 0), "registry_clean": result["registry"].get("clean"), "migrations_clean": result["migrations"].get("clean")})
    return result


def report_drift(*, drift: dict[str, Any], actor: ConfigsActor) -> dict[str, Any]:
    emit_success(actor=actor, action=AuditAction.DRIFT_DETECTED.value, target_type="system", target_id="", parameters=drift)
    return drift