from __future__ import annotations
from typing import Any
from rest_framework import serializers

from apps.configs.models import FeatureFlag, PlatformSetting, SettingDefinition
from apps.configs.validators import validate_feature_flag_key, validate_setting_key


class SettingDefinitionSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    key = serializers.CharField(max_length=128)
    setting_type = serializers.CharField(max_length=16)
    scope = serializers.CharField(max_length=16)
    module = serializers.PrimaryKeyRelatedField(read_only=True)
    module_label = serializers.CharField(source="module.app_label", read_only=True, allow_null=True)
    default_value = serializers.SerializerMethodField()
    validation_schema = serializers.JSONField(required=False)
    enum_values = serializers.ListField(child=serializers.CharField(), required=False)
    is_secret = serializers.BooleanField(required=False)
    is_enabled = serializers.BooleanField(required=False)
    is_deprecated = serializers.BooleanField(required=False)
    requires_restart = serializers.BooleanField(required=False)
    editable_by = serializers.ListField(child=serializers.CharField(), required=False)
    description = serializers.CharField(allow_blank=True, required=False)
    metadata = serializers.JSONField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = SettingDefinition
        fields = ("id", "key", "setting_type", "scope", "module", "module_label", "default_value", "validation_schema", "enum_values", "is_secret", "is_enabled", "is_deprecated", "requires_restart", "editable_by", "description", "metadata", "created_at", "updated_at")

    def validate_key(self, value):
        validate_setting_key(value)
        return value

    def get_default_value(self, obj) -> Any:
        if obj.is_secret:
            return "***"
        return obj.default_value


class SettingDefinitionCreateSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=128)
    setting_type = serializers.ChoiceField(choices=(("string", "string"), ("integer", "integer"), ("float", "float"), ("boolean", "boolean"), ("json", "json"), ("enum", "enum"), ("list", "list"), ("duration", "duration"), ("cron", "cron"), ("secret", "secret")))
    scope = serializers.ChoiceField(choices=(("platform", "platform"), ("tenant", "tenant")), required=False, default="platform")
    default_value = serializers.JSONField(required=False, allow_null=True)
    module_id = serializers.IntegerField(required=False, allow_null=True)
    enum_values = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    is_secret = serializers.BooleanField(required=False, default=False)
    requires_restart = serializers.BooleanField(required=False, default=False)
    editable_by = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    description = serializers.CharField(required=False, allow_blank=True, max_length=2048)
    validation_schema = serializers.JSONField(required=False, default=dict)

    def validate_key(self, value):
        validate_setting_key(value)
        return value


class PlatformSettingSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    definition = serializers.PrimaryKeyRelatedField(read_only=True)
    key = serializers.CharField(source="definition.key", read_only=True)
    setting_type = serializers.CharField(source="definition.setting_type", read_only=True)
    is_secret = serializers.BooleanField(source="definition.is_secret", read_only=True)
    tenant_id = serializers.CharField(read_only=True)
    value = serializers.SerializerMethodField()
    value_hash = serializers.CharField(read_only=True)
    source = serializers.CharField(read_only=True)
    updated_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = PlatformSetting
        fields = ("id", "definition", "key", "setting_type", "is_secret", "tenant_id", "value", "value_hash", "source", "updated_by", "created_at", "updated_at")

    def get_value(self, obj) -> Any:
        if getattr(obj.definition, "is_secret", False) and isinstance(obj.value, str):
            from apps.configs.utils import mask_secret

            return mask_secret(obj.value)
        return obj.value


class SettingGetSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=128)
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)


class SettingSetSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=128)
    value = serializers.JSONField()
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)


class FeatureFlagSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    key = serializers.CharField(max_length=128)
    description = serializers.CharField(allow_blank=True, required=False)
    rollout = serializers.CharField(max_length=16, required=False)
    rollout_percentage = serializers.IntegerField(min_value=0, max_value=100, required=False)
    is_enabled = serializers.BooleanField(required=False)
    tenant_allowlist = serializers.ListField(child=serializers.CharField(), required=False)
    user_allowlist = serializers.ListField(child=serializers.CharField(), required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    metadata = serializers.JSONField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = FeatureFlag
        fields = ("id", "key", "description", "rollout", "rollout_percentage", "is_enabled", "tenant_allowlist", "user_allowlist", "expires_at", "metadata", "created_at", "updated_at")

    def validate_key(self, value):
        validate_feature_flag_key(value)
        return value


class FeatureFlagToggleSerializer(serializers.Serializer):
    enabled = serializers.BooleanField(required=True)


class FeatureFlagUpdateSerializer(serializers.Serializer):
    rollout = serializers.ChoiceField(choices=(("off", "off"), ("on", "on"), ("allowlist", "allowlist"), ("percentage", "percentage")), required=False)
    rollout_percentage = serializers.IntegerField(min_value=0, max_value=100, required=False)
    is_enabled = serializers.BooleanField(required=False)
    tenant_allowlist = serializers.ListField(child=serializers.CharField(), required=False)
    user_allowlist = serializers.ListField(child=serializers.CharField(), required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    description = serializers.CharField(required=False, allow_blank=True, max_length=2048)


class FeatureFlagCheckSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=128)
    tenant_id = serializers.CharField(max_length=64, required=False, allow_blank=True)
    user_id = serializers.CharField(max_length=64, required=False, allow_blank=True)