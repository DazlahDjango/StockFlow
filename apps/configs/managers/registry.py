from __future__ import annotations

from typing import Any

from apps.configs.constants import ModuleCategory, ModuleStatus
from apps.configs.managers.base import PlatformManagerBase, TimestampedManagerBase
from apps.configs.querysets.registry import ModuleDependencyQuerySet, RegisteredModuleQuerySet


class RegisteredModuleManager(PlatformManagerBase):
    def get_queryset(self) -> RegisteredModuleQuerySet:
        return RegisteredModuleQuerySet(self.model, using=self._db)

    def enabled(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().enabled()

    def disabled(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().disabled()

    def in_maintenance(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().in_maintenance()

    def degraded(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().degraded()

    def unhealthy(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().unhealthy()

    def operational(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().operational()

    def by_label(self, label: str) -> RegisteredModuleQuerySet:
        return self.get_queryset().by_label(label)

    def by_labels(self, labels: list[str]) -> RegisteredModuleQuerySet:
        return self.get_queryset().by_labels(labels)

    def by_category(self, category: str) -> RegisteredModuleQuerySet:
        return self.get_queryset().by_category(category)

    def core(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().core()

    def platform(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().platform()

    def business(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().business()

    def integration(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().integration()

    def external(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().external()

    def is_core(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().is_core()

    def is_not_core(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().is_not_core()

    def with_probe(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().with_probe()

    def without_probe(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().without_probe()

    def by_owner(self, owner: str) -> RegisteredModuleQuerySet:
        return self.get_queryset().by_owner(owner)

    def by_version(self, version: str) -> RegisteredModuleQuerySet:
        return self.get_queryset().by_version(version)

    def has_dependencies(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().has_dependencies()

    def without_dependencies(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().without_dependencies()

    def depending_on(self, module_id: int) -> RegisteredModuleQuerySet:
        return self.get_queryset().depending_on(module_id)

    def stale_registrations(self, *, older_than_seconds: int) -> RegisteredModuleQuerySet:
        return self.get_queryset().stale_registrations(older_than_seconds=older_than_seconds)

    def never_seen(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().never_seen()

    def ordered_for_display(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().ordered_for_display()

    def ordered_for_startup(self) -> RegisteredModuleQuerySet:
        return self.get_queryset().ordered_for_startup()

    def get_by_label(self, label: str) -> Any:
        return self.by_label(label).first()

    def exists_by_label(self, label: str) -> bool:
        return self.by_label(label).exists()

    def require_by_label(self, label: str) -> Any:
        module = self.get_by_label(label)
        if module is None:
            raise self.model.DoesNotExist(f"RegisteredModule with app_label '{label}' does not exist.")
        return module

    def upsert_registration(self, *, app_label: str, defaults: dict[str, Any]) -> tuple[Any, bool]:
        return self.update_or_create(app_label=app_label, defaults=defaults)

    def enable_module(self, app_label: str) -> int:
        return self.by_label(app_label).update(status=ModuleStatus.ENABLED.value)

    def disable_module(self, app_label: str) -> int:
        return self.by_label(app_label).update(status=ModuleStatus.DISABLED.value)

    def enter_maintenance(self, app_label: str) -> int:
        return self.by_label(app_label).update(status=ModuleStatus.MAINTENANCE.value)

    def exit_maintenance(self, app_label: str, target_status: str = ModuleStatus.ENABLED.value) -> int:
        return self.by_label(app_label).update(status=target_status)

    def mark_seen(self, app_label: str, moment: Any) -> int:
        return self.by_label(app_label).update(last_seen_at=moment)

    def labels_in(self, statuses: list[str]) -> list[str]:
        return list(self.get_queryset().filter(status__in=statuses).values_list("app_label", flat=True))

    def enabled_labels(self) -> list[str]:
        return list(self.enabled().values_list("app_label", flat=True))

    def operational_labels(self) -> list[str]:
        return list(self.operational().values_list("app_label", flat=True))

    def dependency_map(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for module in self.get_queryset().prefetch_related("dependencies"):
            result[module.app_label] = [dep.app_label for dep in module.dependencies.all()]
        return result

    def reverse_dependency_map(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        through_model = self.model._meta.get_field("dependencies").remote_field.through
        for dependency in ModuleDependencyQuerySet(through_model, using=self._db).select_related("module", "dependency"):
            result.setdefault(dependency.dependency.app_label, []).append(dependency.module.app_label)
        return result


class ModuleDependencyManager(PlatformManagerBase):
    def get_queryset(self) -> ModuleDependencyQuerySet:
        return ModuleDependencyQuerySet(self.model, using=self._db)

    def by_module(self, module_id: int) -> ModuleDependencyQuerySet:
        return self.get_queryset().by_module(module_id)

    def by_dependency(self, dependency_id: int) -> ModuleDependencyQuerySet:
        return self.get_queryset().by_dependency(dependency_id)

    def required(self) -> ModuleDependencyQuerySet:
        return self.get_queryset().required()

    def optional(self) -> ModuleDependencyQuerySet:
        return self.get_queryset().optional()

    def involving(self, module_id: int) -> ModuleDependencyQuerySet:
        return self.get_queryset().involving(module_id)

    def edges_between(self, module_ids: list[int]) -> ModuleDependencyQuerySet:
        return self.get_queryset().edges_between(module_ids)

    def ordered_pairs(self) -> list[tuple[int, int]]:
        return self.get_queryset().ordered_pairs()

    def has_cycle(self) -> bool:
        adjacency: dict[int, set[int]] = {}
        for module_id, dependency_id in self.ordered_pairs():
            adjacency.setdefault(module_id, set()).add(dependency_id)
        visited: set[int] = set()
        stack: set[int] = set()
        def _visit(node: int) -> bool:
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
        return any(_visit(node) for node in list(adjacency))