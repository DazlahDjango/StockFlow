from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, ModuleCategory, ModuleStatus
from apps.configs.managers.registry import ModuleDependencyManager, RegisteredModuleManager
from apps.configs.validators import validate_dotted_path, validate_module_label, validate_version


class RegisteredModule(models.Model):
    app_label = models.CharField(max_length=ConfigDefaults.MODULE_LABEL_MAX_LENGTH, unique=True, db_index=True)
    verbose_name = models.CharField(max_length=255, blank=True, default="")
    version = models.CharField(max_length=64, blank=True, default="")
    category = models.CharField(max_length=32, choices=ModuleCategory.choices(), default=ModuleCategory.BUSINESS.value, db_index=True)
    status = models.CharField(max_length=32, choices=ModuleStatus.choices(), default=ModuleStatus.REGISTERED.value, db_index=True)
    is_core = models.BooleanField(default=False, db_index=True)
    owner = models.CharField(max_length=128, blank=True, default="")
    health_probe = models.CharField(max_length=255, blank=True, default="")
    url_prefix = models.CharField(max_length=255, blank=True, default="")
    api_version = models.CharField(max_length=32, blank=True, default="")
    dependencies = models.ManyToManyField("self", through="ModuleDependency", symmetrical=False, related_name="dependents", blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    registered_at = models.DateTimeField(auto_now_add=True)
    last_seen_at = models.DateTimeField(null=True, blank=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    objects = RegisteredModuleManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_registered_module"
        verbose_name = "Registered Module"
        verbose_name_plural = "Registered Modules"
        ordering = ("category", "app_label", "id")
        indexes = [models.Index(fields=["status", "category"]), models.Index(fields=["is_core", "status"])]

    def __str__(self) -> str:
        return f"{self.app_label} ({self.status})"

    def clean(self) -> None:
        validate_module_label(self.app_label)
        if self.version:
            validate_version(self.version)
        if self.health_probe:
            validate_dotted_path(self.health_probe, field="health_probe")

    def is_enabled(self) -> bool:
        return self.status == ModuleStatus.ENABLED.value

    def is_operational(self) -> bool:
        return self.status in (ModuleStatus.ENABLED.value, ModuleStatus.DEGRADED.value)

    def is_in_maintenance(self) -> bool:
        return self.status == ModuleStatus.MAINTENANCE.value


class ModuleDependency(models.Model):
    module = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="dependency_links")
    dependency = models.ForeignKey(RegisteredModule, on_delete=models.CASCADE, related_name="dependent_links")
    is_required = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = ModuleDependencyManager()

    class Meta:
        db_table = "configs_module_dependency"
        verbose_name = "Module Dependency"
        verbose_name_plural = "Module Dependencies"
        ordering = ("module_id", "dependency_id", "id")
        constraints = [models.UniqueConstraint(fields=["module", "dependency"], name="configs_unique_module_dependency"), models.CheckConstraint(condition=~models.Q(module=models.F("dependency")), name="configs_no_self_dependency")]
        indexes = [models.Index(fields=["module", "dependency"]), models.Index(fields=["dependency", "module"])]

    def __str__(self) -> str:
        return f"{self.module.app_label} -> {self.dependency.app_label}"