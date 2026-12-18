from __future__ import annotations
from typing import Any
from rest_framework import serializers

from apps.configs.models import ModuleDependency, RegisteredModule
from apps.configs.validators import validate_dotted_path, validate_module_label, validate_version


class RegisteredModuleSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    app_label = serializers.CharField(max_length=64)
    verbose_name = serializers.CharField(max_length=255, allow_blank=True, required=False)
    version = serializers.CharField(max_length=64, allow_blank=True, required=False)
    category = serializers.CharField(max_length=32)
    status = serializers.CharField(read_only=True)
    is_core = serializers.BooleanField(required=False)
    owner = serializers.CharField(max_length=128, allow_blank=True, required=False)
    health_probe = serializers.CharField(max_length=255, allow_blank=True, required=False)
    url_prefix = serializers.CharField(max_length=255, allow_blank=True, required=False)
    api_version = serializers.CharField(max_length=32, allow_blank=True, required=False)
    dependencies = serializers.SerializerMethodField()
    metadata = serializers.JSONField(required=False)
    registered_at = serializers.DateTimeField(read_only=True)
    last_seen_at = serializers.DateTimeField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = RegisteredModule
        fields = ("id", "app_label", "verbose_name", "version", "category", "status", "is_core", "owner", "health_probe", "url_prefix", "api_version", "dependencies", "metadata", "registered_at", "last_seen_at", "created_at", "updated_at")

    def validate_app_label(self, value):
        validate_module_label(value)
        return value

    def validate_version(self, value):
        if value:
            validate_version(value)
        return value

    def validate_health_probe(self, value):
        if value:
            validate_dotted_path(value, field="health_probe")
        return value

    def get_dependencies(self, obj) -> list[dict[str, Any]]:
        return [{"id": dep.id, "app_label": dep.app_label} for dep in obj.dependencies.all()]


class RegisteredModuleCreateSerializer(serializers.Serializer):
    app_label = serializers.CharField(max_length=64)
    verbose_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    version = serializers.CharField(max_length=64, required=False, allow_blank=True)
    category = serializers.CharField(max_length=32, required=False)
    owner = serializers.CharField(max_length=128, required=False, allow_blank=True)
    health_probe = serializers.CharField(max_length=255, required=False, allow_blank=True)
    url_prefix = serializers.CharField(max_length=255, required=False, allow_blank=True)
    api_version = serializers.CharField(max_length=32, required=False, allow_blank=True)
    dependencies = serializers.ListField(child=serializers.CharField(max_length=64), required=False, default=list)
    metadata = serializers.JSONField(required=False, default=dict)
    is_core = serializers.BooleanField(required=False, default=False)
    is_enabled = serializers.BooleanField(required=False, allow_null=True)


class ModuleDependencySerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    module = serializers.PrimaryKeyRelatedField(queryset=RegisteredModule.objects.all())
    dependency = serializers.PrimaryKeyRelatedField(queryset=RegisteredModule.objects.all())
    module_label = serializers.CharField(source="module.app_label", read_only=True)
    dependency_label = serializers.CharField(source="dependency.app_label", read_only=True)
    is_required = serializers.BooleanField(required=False)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = ModuleDependency
        fields = ("id", "module", "dependency", "module_label", "dependency_label", "is_required", "created_at", "updated_at")

    def validate(self, attrs):
        if attrs.get("module") and attrs.get("dependency") and attrs["module"].id == attrs["dependency"].id:
            raise serializers.ValidationError("A module cannot depend on itself.")
        return attrs


class ModuleSyncSerializer(serializers.Serializer):
    installed_apps = serializers.ListField(child=serializers.CharField(), required=True)
    registry_snapshot = serializers.JSONField(required=False, default=dict)


class ModuleStateActionSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, max_length=2048)


class ModuleMaintenanceExitSerializer(serializers.Serializer):
    target_status = serializers.ChoiceField(choices=(("enabled", "enabled"), ("disabled", "disabled"), ("registered", "registered")), required=False, default="enabled")