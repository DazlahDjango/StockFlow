from __future__ import annotations

from typing import Any

from apps.configs.access.actor import ConfigsActor
from apps.configs.access.policies import assert_can_perform_action
from apps.configs.constants import AuditAction, ModuleStatus
from apps.configs.exceptions import ModuleDependencyCycleError, ModuleDependencyError, ModuleNotFoundError, ModuleStateError
from apps.configs.managers.registry import ModuleDependencyManager, RegisteredModuleManager
from apps.configs.registry import dependent_modules_of, module_dependency_map, module_reverse_dependency_map, register_module, sync_module_registry, unregister_module, validate_registry
from apps.configs.services.audit import emit_success


def register(*, app_label: str, actor: ConfigsActor, **kwargs: Any) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_REGISTERED.value)
    module, created = register_module(app_label=app_label, **kwargs)
    emit_success(actor=actor, action=AuditAction.MODULE_REGISTERED.value, target_type="registered_module", target_id=str(module.id), parameters={"app_label": app_label, "created": created, "version": kwargs.get("version", "")})
    return {"module": _serialize(module), "created": created}


def sync(*, installed_apps: list[str], actor: ConfigsActor, registry_snapshot: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_SYNCED.value)
    result = sync_module_registry(installed_apps=installed_apps, registry_snapshot=registry_snapshot)
    emit_success(actor=actor, action=AuditAction.MODULE_SYNCED.value, target_type="registered_module", target_id="", parameters=result)
    return result


def unregister(*, app_label: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_DISABLED.value)
    dependents = dependent_modules_of(app_label)
    if dependents:
        raise ModuleDependencyError(f"Cannot unregister '{app_label}': modules depend on it: {dependents}.")
    deleted = unregister_module(app_label)
    return {"app_label": app_label, "deleted": deleted}


def enable(*, app_label: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_ENABLED.value)
    manager = RegisteredModuleManager()
    module = manager.get_by_label(app_label)
    if module is None:
        raise ModuleNotFoundError(f"Module '{app_label}' is not registered.")
    manager.enable_module(app_label)
    emit_success(actor=actor, action=AuditAction.MODULE_ENABLED.value, target_type="registered_module", target_id=str(module.id), parameters={"app_label": app_label})
    return {"app_label": app_label, "status": ModuleStatus.ENABLED.value}


def disable(*, app_label: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_DISABLED.value)
    manager = RegisteredModuleManager()
    module = manager.get_by_label(app_label)
    if module is None:
        raise ModuleNotFoundError(f"Module '{app_label}' is not registered.")
    if module.is_core:
        raise ModuleStateError("Core modules cannot be disabled.")
    dependents = dependent_modules_of(app_label)
    active_dependents = [label for label in dependents if manager.get_by_label(label) and manager.get_by_label(label).is_operational()]
    if active_dependents:
        raise ModuleDependencyError(f"Cannot disable '{app_label}': operational modules depend on it: {active_dependents}.")
    manager.disable_module(app_label)
    emit_success(actor=actor, action=AuditAction.MODULE_DISABLED.value, target_type="registered_module", target_id=str(module.id), parameters={"app_label": app_label})
    return {"app_label": app_label, "status": ModuleStatus.DISABLED.value}


def enter_maintenance(*, app_label: str, actor: ConfigsActor) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_MAINTENANCE_ENTERED.value)
    manager = RegisteredModuleManager()
    module = manager.get_by_label(app_label)
    if module is None:
        raise ModuleNotFoundError(f"Module '{app_label}' is not registered.")
    manager.enter_maintenance(app_label)
    emit_success(actor=actor, action=AuditAction.MODULE_MAINTENANCE_ENTERED.value, target_type="registered_module", target_id=str(module.id), parameters={"app_label": app_label})
    return {"app_label": app_label, "status": ModuleStatus.MAINTENANCE.value}


def exit_maintenance(*, app_label: str, actor: ConfigsActor, target_status: str = ModuleStatus.ENABLED.value) -> dict[str, Any]:
    assert_can_perform_action(actor, AuditAction.MODULE_MAINTENANCE_EXITED.value)
    manager = RegisteredModuleManager()
    module = manager.get_by_label(app_label)
    if module is None:
        raise ModuleNotFoundError(f"Module '{app_label}' is not registered.")
    manager.exit_maintenance(app_label, target_status=target_status)
    emit_success(actor=actor, action=AuditAction.MODULE_MAINTENANCE_EXITED.value, target_type="registered_module", target_id=str(module.id), parameters={"app_label": app_label, "target_status": target_status})
    return {"app_label": app_label, "status": target_status}


def get_module(*, app_label: str) -> dict[str, Any]:
    module = RegisteredModuleManager().get_by_label(app_label)
    if module is None:
        raise ModuleNotFoundError(f"Module '{app_label}' is not registered.")
    return _serialize(module)


def list_modules(*, category: str | None = None, status: str | None = None) -> list[dict[str, Any]]:
    manager = RegisteredModuleManager()
    queryset = manager.ordered_for_display()
    if category:
        queryset = queryset.by_category(category)
    if status:
        queryset = queryset.filter(status=status)
    return [_serialize(module) for module in queryset]


def dependency_map() -> dict[str, list[str]]:
    return module_dependency_map()


def reverse_dependency_map() -> dict[str, list[str]]:
    return module_reverse_dependency_map()


def dependents_of(*, app_label: str) -> list[str]:
    return dependent_modules_of(app_label)


def validate(*, actor: ConfigsActor) -> dict[str, Any]:
    return validate_registry()


def _serialize(module: Any) -> dict[str, Any]:
    return {"id": module.id, "app_label": module.app_label, "verbose_name": module.verbose_name, "version": module.version, "category": module.category, "status": module.status, "is_core": module.is_core, "owner": module.owner, "health_probe": module.health_probe, "url_prefix": module.url_prefix, "api_version": module.api_version, "last_seen_at": module.last_seen_at.isoformat() if module.last_seen_at else None}