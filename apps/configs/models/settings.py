from __future__ import annotations

from django.db import models

from apps.configs.constants import ConfigDefaults, FeatureFlagRollout, SettingScope, SettingSource, SettingType
from apps.configs.managers.settings import FeatureFlagManager, PlatformSettingManager, SettingDefinitionManager
from apps.configs.models.registry import RegisteredModule
from apps.configs.validators import validate_feature_flag_key, validate_setting_key


class SettingDefinition(models.Model):
    key = models.CharField(max_length=ConfigDefaults.SETTING_KEY_MAX_LENGTH, unique=True, db_index=True)
    setting_type = models.CharField(max_length=16, choices=SettingType.choices(), db_index=True)
    scope = models.CharField(max_length=16, choices=SettingScope.choices(), default=SettingScope.PLATFORM.value, db_index=True)
    module = models.ForeignKey(RegisteredModule, on_delete=models.SET_NULL, null=True, blank=True, related_name="setting_definitions")
    default_value = models.JSONField(null=True, blank=True)
    validation_schema = models.JSONField(default=dict, blank=True)
    enum_values = models.JSONField(default=list, blank=True)
    is_secret = models.BooleanField(default=False, db_index=True)
    is_enabled = models.BooleanField(default=True, db_index=True)
    is_deprecated = models.BooleanField(default=False, db_index=True)
    requires_restart = models.BooleanField(default=False)
    editable_by = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = SettingDefinitionManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_setting_definition"
        verbose_name = "Setting Definition"
        verbose_name_plural = "Setting Definitions"
        ordering = ("scope", "key", "id")
        constraints = [models.UniqueConstraint(fields=["key"], condition=models.Q(is_deleted=False), name="configs_unique_active_setting_key")]
        indexes = [models.Index(fields=["scope", "is_enabled"]), models.Index(fields=["setting_type", "is_secret"]), models.Index(fields=["module", "is_enabled"])]

    def __str__(self) -> str:
        return f"{self.key} ({self.setting_type}/{self.scope})"

    def clean(self) -> None:
        validate_setting_key(self.key)

    def is_platform_scoped(self) -> bool:
        return self.scope == SettingScope.PLATFORM.value

    def is_tenant_scoped(self) -> bool:
        return self.scope == SettingScope.TENANT.value

    def is_editable_by(self, role_code: str) -> bool:
        if not self.editable_by:
            return True
        return role_code in self.editable_by


class PlatformSetting(models.Model):
    definition = models.ForeignKey(SettingDefinition, on_delete=models.CASCADE, related_name="values")
    tenant_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    value = models.JSONField(null=True, blank=True)
    value_hash = models.CharField(max_length=128, blank=True, default="", db_index=True)
    source = models.CharField(max_length=16, choices=SettingSource.choices(), default=SettingSource.PLATFORM.value, db_index=True)
    updated_by = models.CharField(max_length=64, blank=True, default="")
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PlatformSettingManager()

    class Meta:
        db_table = "configs_platform_setting"
        verbose_name = "Platform Setting"
        verbose_name_plural = "Platform Settings"
        ordering = ("definition_id", "tenant_id", "id")
        constraints = [models.UniqueConstraint(fields=["definition", "tenant_id"], name="configs_unique_setting_per_tenant")]
        indexes = [models.Index(fields=["definition", "tenant_id"]), models.Index(fields=["tenant_id", "source"]), models.Index(fields=["updated_at"])]

    def __str__(self) -> str:
        return f"{self.definition.key}@{self.tenant_id or 'platform'}"

    def is_platform_value(self) -> bool:
        return not self.tenant_id

    def is_tenant_override(self) -> bool:
        return bool(self.tenant_id)


class FeatureFlag(models.Model):
    key = models.CharField(max_length=ConfigDefaults.FEATURE_FLAG_KEY_MAX_LENGTH, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    rollout = models.CharField(max_length=16, choices=FeatureFlagRollout.choices(), default=FeatureFlagRollout.OFF.value, db_index=True)
    rollout_percentage = models.PositiveSmallIntegerField(default=0)
    is_enabled = models.BooleanField(default=True, db_index=True)
    tenant_allowlist = models.JSONField(default=list, blank=True)
    user_allowlist = models.JSONField(default=list, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = FeatureFlagManager()
    all_objects = models.Manager()

    class Meta:
        db_table = "configs_feature_flag"
        verbose_name = "Feature Flag"
        verbose_name_plural = "Feature Flags"
        ordering = ("key", "id")
        constraints = [models.UniqueConstraint(fields=["key"], condition=models.Q(is_deleted=False), name="configs_unique_active_flag_key"), models.CheckConstraint(condition=models.Q(rollout_percentage__gte=0, rollout_percentage__lte=100), name="configs_feature_flag_percentage_range")]
        indexes = [models.Index(fields=["rollout", "is_enabled"]), models.Index(fields=["expires_at"])]

    def __str__(self) -> str:
        return f"{self.key} ({self.rollout})"

    def clean(self) -> None:
        validate_feature_flag_key(self.key)
        if self.rollout_percentage < 0 or self.rollout_percentage > 100:
            raise models.ValidationError("rollout_percentage must be between 0 and 100.")

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        from apps.configs.utils import now

        return self.expires_at < now()