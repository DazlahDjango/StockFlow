from __future__ import annotations

from typing import Any
from django.db import models
from apps.configs.constants import ModuleCategory, ModuleStatus
from apps.configs.querysets.base import PlatformQuerySet


class RegisteredModuleQuerySet(PlatformQuerySet):
    def enabled(self) -> "RegisteredModuleQuerySet":
        return self.filter(status=ModuleStatus.ENABLED.value)

    def disabled(self) -> "RegisteredModuleQuerySet":
        return self.filter(status=ModuleStatus.DISABLED.value)

    def in_maintenance(self) -> "RegisteredModuleQuerySet":
        return self.filter(status=ModuleStatus.MAINTENANCE.value)

    def degraded(self) -> "RegisteredModuleQuerySet":
        return self.filter(status=ModuleStatus.DEGRADED.value)

    def unhealthy(self) -> "RegisteredModuleQuerySet":
        return self.filter(status=ModuleStatus.UNHEALTHY.value)

    def operational(self) -> "RegisteredModuleQuerySet":
        return self.filter(status__in=(ModuleStatus.ENABLED.value, ModuleStatus.DEGRADED.value))

    def by_label(self, label: str) -> "RegisteredModuleQuerySet":
        if not label:
            return self.none()
        return self.filter(app_label=label)

    def by_labels(self, labels: list[str]) -> "RegisteredModuleQuerySet":
        if not labels:
            return self.none()
        return self.filter(app_label__in=labels)

    def by_category(self, category: str) -> "RegisteredModuleQuerySet":
        return self.filter(category=category)

    def core(self) -> "RegisteredModuleQuerySet":
        return self.filter(category=ModuleCategory.CORE.value)

    def platform(self) -> "RegisteredModuleQuerySet":
        return self.filter(category=ModuleCategory.PLATFORM.value)

    def business(self) -> "RegisteredModuleQuerySet":
        return self.filter(category=ModuleCategory.BUSINESS.value)

    def integration(self) -> "RegisteredModuleQuerySet":
        return self.filter(category=ModuleCategory.INTEGRATION.value)

    def external(self) -> "RegisteredModuleQuerySet":
        return self.filter(category=ModuleCategory.EXTERNAL.value)

    def is_core(self) -> "RegisteredModuleQuerySet":
        return self.filter(is_core=True)

    def is_not_core(self) -> "RegisteredModuleQuerySet":
        return self.filter(is_core=False)

    def with_probe(self) -> "RegisteredModuleQuerySet":
        return self.exclude(health_probe="")

    def without_probe(self) -> "RegisteredModuleQuerySet":
        return self.filter(health_probe="")

    def by_owner(self, owner: str) -> "RegisteredModuleQuerySet":
        if not owner:
            return self.none()
        return self.filter(owner=owner)

    def by_version(self, version: str) -> "RegisteredModuleQuerySet":
        if not version:
            return self.none()
        return self.filter(version=version)

    def has_dependencies(self) -> "RegisteredModuleQuerySet":
        return self.filter(dependencies__isnull=False).distinct()

    def without_dependencies(self) -> "RegisteredModuleQuerySet":
        return self.filter(dependencies__isnull=True)

    def depending_on(self, module_id: int) -> "RegisteredModuleQuerySet":
        return self.filter(dependencies__id=module_id).distinct()

    def stale_registrations(self, *, older_than_seconds: int) -> "RegisteredModuleQuerySet":
        from django.utils import timezone

        cutoff = timezone.now() - timezone.timedelta(seconds=older_than_seconds)
        return self.filter(last_seen_at__lt=cutoff)

    def never_seen(self) -> "RegisteredModuleQuerySet":
        return self.filter(last_seen_at__isnull=True)

    def ordered_for_display(self) -> "RegisteredModuleQuerySet":
        return self.order_by("category", "app_label", "id")

    def ordered_for_startup(self) -> "RegisteredModuleQuerySet":
        return self.order_by("is_core", "category", "app_label", "id")


class ModuleDependencyQuerySet(PlatformQuerySet):
    def by_module(self, module_id: int) -> "ModuleDependencyQuerySet":
        return self.filter(module_id=module_id)

    def by_dependency(self, dependency_id: int) -> "ModuleDependencyQuerySet":
        return self.filter(dependency_id=dependency_id)

    def required(self) -> "ModuleDependencyQuerySet":
        return self.filter(is_required=True)

    def optional(self) -> "ModuleDependencyQuerySet":
        return self.filter(is_required=False)

    def involving(self, module_id: int) -> "ModuleDependencyQuerySet":
        return self.filter(module_id=module_id) | self.filter(dependency_id=module_id)

    def edges_between(self, module_ids: list[int]) -> "ModuleDependencyQuerySet":
        if not module_ids:
            return self.none()
        return self.filter(module_id__in=module_ids, dependency_id__in=module_ids)

    def cycles_candidates(self) -> "ModuleDependencyQuerySet":
        return self.filter(module_id=models.F("dependency_id")) if False else self.filter(module_id__isnull=False)

    def ordered_pairs(self) -> list[tuple[int, int]]:
        return list(self.values_list("module_id", "dependency_id"))