from __future__ import annotations

from rest_framework import serializers

from apps.configs.models import BackupChainLink, BackupJob, BackupManifest
from apps.configs.validators import validate_checksum_algorithm, validate_compression


class BackupJobSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    backup_type = serializers.CharField(read_only=True)
    scope = serializers.CharField(read_only=True)
    trigger = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    compression = serializers.CharField(read_only=True)
    checksum_algorithm = serializers.CharField(read_only=True)
    storage_backend = serializers.PrimaryKeyRelatedField(read_only=True)
    storage_backend_name = serializers.CharField(source="storage_backend.name", read_only=True, allow_null=True)
    target_tenant_id = serializers.CharField(read_only=True)
    parent_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    root_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    chain_sequence = serializers.IntegerField(read_only=True)
    encryption_key = serializers.PrimaryKeyRelatedField(read_only=True)
    checksum = serializers.CharField(read_only=True)
    size_bytes = serializers.IntegerField(read_only=True)
    error_message = serializers.CharField(read_only=True)
    scheduled_at = serializers.DateTimeField(read_only=True, allow_null=True)
    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)
    verified_at = serializers.DateTimeField(read_only=True, allow_null=True)
    timeout_at = serializers.DateTimeField(read_only=True, allow_null=True)
    correlation_id = serializers.CharField(read_only=True)
    created_by = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = BackupJob
        fields = ("id", "backup_type", "scope", "trigger", "status", "compression", "checksum_algorithm", "storage_backend", "storage_backend_name", "target_tenant_id", "parent_backup", "root_backup", "chain_sequence", "encryption_key", "checksum", "size_bytes", "error_message", "scheduled_at", "started_at", "completed_at", "verified_at", "timeout_at", "correlation_id", "created_by", "created_at", "updated_at")


class BackupCreateSerializer(serializers.Serializer):
    backup_type = serializers.ChoiceField(choices=(("full", "full"), ("incremental", "incremental"), ("differential", "differential"), ("synthetic", "synthetic"), ("cdp", "cdp")))
    scope = serializers.ChoiceField(choices=(("database", "database"), ("config", "config"), ("media", "media"), ("full_system", "full_system"), ("tenant", "tenant")), required=False, default="database")
    target_tenant_id = serializers.CharField(required=False, allow_blank=True, default="")
    storage_backend_ids = serializers.ListField(child=serializers.IntegerField(), required=False, default=None)
    parent_backup_id = serializers.IntegerField(required=False, allow_null=True, default=None)
    verify = serializers.BooleanField(required=False, default=True)
    correlation_id = serializers.CharField(required=False, allow_blank=True, max_length=128)


class BackupVerifySerializer(serializers.Serializer):
    backup_id = serializers.IntegerField()


class BackupPruneSerializer(serializers.Serializer):
    older_than_days = serializers.IntegerField(required=False, min_value=1)
    dry_run = serializers.BooleanField(required=False, default=True)


class BackupCancelSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=2048, required=False, allow_blank=True)


class BackupManifestSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    backup = serializers.PrimaryKeyRelatedField(read_only=True)
    storage_backend = serializers.PrimaryKeyRelatedField(read_only=True)
    storage_backend_name = serializers.CharField(source="storage_backend.name", read_only=True)
    object_key = serializers.CharField(read_only=True)
    checksum = serializers.CharField(read_only=True)
    size_bytes = serializers.IntegerField(read_only=True)
    is_present = serializers.BooleanField(read_only=True)
    checksum_verified = serializers.BooleanField(read_only=True)
    verified_at = serializers.DateTimeField(read_only=True, allow_null=True)
    error_message = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = BackupManifest
        fields = ("id", "backup", "storage_backend", "storage_backend_name", "object_key", "checksum", "size_bytes", "is_present", "checksum_verified", "verified_at", "error_message", "created_at", "updated_at")


class BackupChainLinkSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(read_only=True)
    root_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    backup = serializers.PrimaryKeyRelatedField(read_only=True)
    parent_backup = serializers.PrimaryKeyRelatedField(read_only=True)
    sequence = serializers.IntegerField(read_only=True)
    depth = serializers.IntegerField(read_only=True)
    is_intact = serializers.BooleanField(read_only=True)
    break_reason = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = BackupChainLink
        fields = ("id", "root_backup", "backup", "parent_backup", "sequence", "depth", "is_intact", "break_reason", "created_at", "updated_at")


class BackupVerificationReportSerializer(serializers.Serializer):
    backup_id = serializers.IntegerField()
    passed = serializers.BooleanField()
    chain_length = serializers.IntegerField(required=False, allow_null=True)
    verified_at = serializers.DateTimeField(required=False, allow_null=True)
    error = serializers.CharField(required=False, allow_blank=True)
    checksum = serializers.DictField(required=False)
    chain = serializers.DictField(required=False)