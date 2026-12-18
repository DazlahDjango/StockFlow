from __future__ import annotations

from typing import Any

from apps.configs.constants import ModuleCategory, ModuleStatus
from apps.configs.exceptions import ModuleDependencyCycleError, ModuleDependencyError, ModuleProbeResolutionError, RegistryError
from apps.configs.managers.registry import ModuleDependencyManager, RegisteredModuleManager
from apps.configs.registry.probes import probe_exists
from apps.configs.validators import validate_dotted_path, validate_module_label, validate_version
from apps.configs.utils import now


def _validate_registration_payload(*, app_label: str, version: str, health_probe: str, dependencies: tuple[str, ...] | list[str]) -> None:
    validate_module_label(app_label)
    if version:
        validate_version(version)
    if health_probe:
        validate_dotted_path(health_probe, field="health_probe")
    for dependency in dependencies:
        validate_module_label(dependency)


def _resolve_category(category: str | None, default: str = ModuleCategory.BUSINESS.value) -> str:
    if not category:
        return default
    if category not in ModuleCategory.values():
        raise RegistryError(f"Unsupported module category: {category}.")
    return category


def _resolve_status(is_enabled: bool | None) -> str:
    if is_enabled is None:
        return ModuleStatus.REGISTERED.value
    return ModuleStatus.ENABLED.value if is_enabled else ModuleStatus.DISABLED.value


def _dependency_cycle_exists(module_label: str, dependency_labels: list[str]) -> bool:
    if module_label in dependency_labels:
        return True
    from apps.configs.models.registry import ModuleDependency, RegisteredModule

    manager: ModuleDependencyManager = ModuleDependency.objects
    existing = manager.ordered_pairs()
    adjacency: dict[str, set[str]] = {}

    id_to_label = {module.id: module.app_label for module in RegisteredModule.objects.all()}
    for module_id, dependency_id in existing:
        adjacency.setdefault(id_to_label.get(module_id, ""), set()).add(id_to_label.get(dependency_id, ""))
    for dep_label in dependency_labels:
        adjacency.setdefault(module_label, set()).add(dep_label)
    visited: set[str] = set()
    stack: set[str] = set()
    def _visit(node: str) -> bool:
        if node in stack:
            return True
        if node in visited:
            return False
        visited.add(node)
        stack.add(node)
        for neighbour in adjacency.get(node, ()):
            if _visit(neighbour):
                return True
        stack.remove(node)
        return False
    return _visit(module_label)


def _link_dependencies(module: Any, dependency_labels: list[str]) -> None:
    from apps.configs.models.registry import ModuleDependency, RegisteredModule

    manager: ModuleDependencyManager = ModuleDependency.objects
    manager.by_module(module.id).delete()
    for label in dependency_labels:
        dependency = RegisteredModule.objects.filter(app_label=label).first()
        if dependency is None:
            raise ModuleDependencyError(f"Dependency '{label}' for module '{module.app_label}' is not registered.")
        if dependency.id == module.id:
            raise ModuleDependencyError(f"Module '{module.app_label}' cannot depend on itself.")
        manager.create(module=module, dependency=dependency, is_required=True)


def register_module(*, app_label: str, verbose_name: str = "", version: str = "", category: str | None = None, owner: str = "", health_probe: str = "", url_prefix: str = "", api_version: str = "", dependencies: tuple[str, ...] | list[str] = (), metadata: dict[str, Any] | None = None, is_core: bool = False, is_enabled: bool | None = None) -> tuple[Any, bool]:
    from apps.configs.models.registry import RegisteredModule

    _validate_registration_payload(app_label=app_label, version=version, health_probe=health_probe, dependencies=dependencies)
    resolved_category = _resolve_category(category)
    if health_probe and not probe_exists(health_probe):
        raise ModuleProbeResolutionError(f"Health probe '{health_probe}' for module '{app_label}' could not be resolved.")
    dependency_labels = list(dependencies)
    if dependency_labels and _dependency_cycle_exists(app_label, dependency_labels):
        raise ModuleDependencyCycleError(f"Registering '{app_label}' would introduce a dependency cycle.")
    manager: RegisteredModuleManager = RegisteredModule.objects
    existing = manager.get_by_label(app_label)
    resolved_status = existing.status if existing is not None and is_enabled is None else _resolve_status(is_enabled)
    defaults = {"verbose_name": verbose_name or app_label.replace("_", " ").title(), "version": version, "category": resolved_category, "status": resolved_status, "owner": owner, "health_probe": health_probe, "url_prefix": url_prefix, "api_version": api_version, "metadata": metadata or {}, "is_core": is_core, "last_seen_at": now()}
    module, created = manager.upsert_registration(app_label=app_label, defaults=defaults)
    if dependency_labels:
        _link_dependencies(module, dependency_labels)
    return module, created


def connect_module_registration(app_config: Any, **registration: Any) -> None:
    from django.db.models.signals import post_migrate

    app_label = app_config.label
    verbose_name = str(app_config.verbose_name)

    def _register_module(sender: Any, **kwargs: Any) -> None:
        register_module(
            app_label=app_label,
            verbose_name=verbose_name,
            **registration,
        )

    post_migrate.connect(
        _register_module,
        sender=app_config,
        weak=False,
        dispatch_uid=f"configs.register_module.{app_label}",
    )


def unregister_module(app_label: str) -> int:
    from apps.configs.models.registry import ModuleDependency, RegisteredModule

    manager: RegisteredModuleManager = RegisteredModule.objects
    module = manager.get_by_label(app_label)
    if module is None:
        return 0
    dependency_manager: ModuleDependencyManager = ModuleDependency.objects
    dependency_manager.by_dependency(module.id).delete()
    dependency_manager.by_module(module.id).delete()
    deleted, _ = module.delete()
    return deleted


def sync_module_registry(*, installed_apps: list[str], registry_snapshot: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    from apps.configs.models.registry import RegisteredModule

    snapshot = registry_snapshot or {}
    manager: RegisteredModuleManager = RegisteredModule.objects
    existing_labels = set(manager.values_list("app_label", flat=True))
    installed_set = set(installed_apps)
    registered: list[str] = []
    updated: list[str] = []
    missing: list[str] = []
    removed: list[str] = []
    for label in installed_apps:
        if label in existing_labels:
            manager.mark_seen(label, now())
            updated.append(label)
            continue
        payload = snapshot.get(label, {})
        try:
            register_module(app_label=label, verbose_name=payload.get("verbose_name", ""), version=payload.get("version", ""), category=payload.get("category"), owner=payload.get("owner", ""), health_probe=payload.get("health_probe", ""), url_prefix=payload.get("url_prefix", ""), api_version=payload.get("api_version", ""), dependencies=payload.get("dependencies", ()), metadata=payload.get("metadata", {}), is_core=payload.get("is_core", False), is_enabled=payload.get("is_enabled"))
            registered.append(label)
        except Exception:
            missing.append(label)
    for label in existing_labels - installed_set:
        unregister_module(label)
        removed.append(label)
    return {"registered": registered, "updated": updated, "missing": missing, "removed": removed}


def validate_registry() -> dict[str, Any]:
    from apps.configs.models.registry import RegisteredModule

    manager: RegisteredModuleManager = RegisteredModule.objects
    modules = list(manager.ordered_for_display())
    invalid_probes: list[str] = []
    missing_dependencies: list[str] = []
    for module in modules:
        if module.health_probe and not probe_exists(module.health_probe):
            invalid_probes.append(module.app_label)
        for dependency in module.dependencies.all():
            if not dependency.is_operational():
                missing_dependencies.append(f"{module.app_label}->{dependency.app_label}")
    from apps.configs.models.registry import ModuleDependency

    dependency_manager: ModuleDependencyManager = ModuleDependency.objects
    has_cycle = dependency_manager.has_cycle()
    return {"total_modules": len(modules), "invalid_probes": invalid_probes, "missing_dependencies": missing_dependencies, "has_cycle": has_cycle, "valid": not invalid_probes and not missing_dependencies and not has_cycle}


def refresh_registration(app_label: str, *, verbose_name: str = "", version: str = "", category: str | None = None, owner: str = "", health_probe: str = "", url_prefix: str = "", api_version: str = "", metadata: dict[str, Any] | None = None) -> Any:
    return register_module(app_label=app_label, verbose_name=verbose_name, version=version, category=category, owner=owner, health_probe=health_probe, url_prefix=url_prefix, api_version=api_version, metadata=metadata, dependencies=())[0]


def module_dependency_map() -> dict[str, list[str]]:
    from apps.configs.models.registry import RegisteredModule

    manager: RegisteredModuleManager = RegisteredModule.objects
    return manager.dependency_map()


def module_reverse_dependency_map() -> dict[str, list[str]]:
    from apps.configs.models.registry import RegisteredModule

    manager: RegisteredModuleManager = RegisteredModule.objects
    return manager.reverse_dependency_map()


def dependent_modules_of(app_label: str) -> list[str]:
    from apps.configs.models.registry import RegisteredModule

    module = RegisteredModule.objects.filter(app_label=app_label).first()
    if module is None:
        return []
    manager: RegisteredModuleManager = RegisteredModule.objects
    return [dependent.app_label for dependent in manager.depending_on(module.id)]