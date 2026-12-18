from __future__ import annotations

import django_filters as filters

from apps.configs.models import BackupChainLink, BackupJob, BackupManifest
from apps.configs.api.filters.base import ConfigsFilterSet


class BackupJobFilter(ConfigsFilterSet):
    backup_type = filters.CharFilter(field_name="backup_type")
    scope = filters.CharFilter(field_name="scope")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("queued", "queued"), ("running", "running"), ("succeeded", "succeeded"), ("failed", "failed"), ("verified", "verified"), ("corrupted", "corrupted"), ("pruned", "pruned"), ("cancelled", "cancelled")))
    trigger = filters.CharFilter(field_name="trigger")
    storage_backend = filters.NumberFilter(field_name="storage_backend_id")
    target_tenant_id = filters.CharFilter(field_name="target_tenant_id")
    parent_backup = filters.NumberFilter(field_name="parent_backup_id")
    root_backup = filters.NumberFilter(field_name="root_backup_id")
    encryption_key = filters.NumberFilter(field_name="encryption_key_id")
    has_checksum = filters.BooleanFilter(method="filter_has_checksum")
    has_error = filters.BooleanFilter(method="filter_has_error")
    verified_after = filters.IsoDateTimeFilter(field_name="verified_at", lookup_expr="gte")
    verified_before = filters.IsoDateTimeFilter(field_name="verified_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")
    completed_before = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="lte")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    started_before = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="lte")
    size_min = filters.NumberFilter(field_name="size_bytes", lookup_expr="gte")
    size_max = filters.NumberFilter(field_name="size_bytes", lookup_expr="lte")
    correlation_id = filters.CharFilter(field_name="correlation_id")
    created_by = filters.CharFilter(field_name="created_by", lookup_expr="iexact")

    class Meta:
        model = BackupJob
        fields = ("backup_type", "scope", "status", "trigger", "storage_backend", "target_tenant_id")

    def filter_has_checksum(self, queryset, name, value):
        if value:
            return queryset.exclude(checksum="")
        return queryset.filter(checksum="")

    def filter_has_error(self, queryset, name, value):
        if value:
            return queryset.exclude(error_message="")
        return queryset.filter(error_message="")


class BackupManifestFilter(ConfigsFilterSet):
    backup = filters.NumberFilter(field_name="backup_id")
    storage_backend = filters.NumberFilter(field_name="storage_backend_id")
    is_present = filters.BooleanFilter(field_name="is_present")
    checksum_verified = filters.BooleanFilter(field_name="checksum_verified")
    object_key = filters.CharFilter(field_name="object_key", lookup_expr="icontains")
    checksum = filters.CharFilter(field_name="checksum", lookup_expr="iexact")

    class Meta:
        model = BackupManifest
        fields = ("backup", "storage_backend", "is_present", "checksum_verified")


class BackupChainLinkFilter(ConfigsFilterSet):
    root_backup = filters.NumberFilter(field_name="root_backup_id")
    backup = filters.NumberFilter(field_name="backup_id")
    parent_backup = filters.NumberFilter(field_name="parent_backup_id")
    is_intact = filters.BooleanFilter(field_name="is_intact")
    depth_min = filters.NumberFilter(field_name="depth", lookup_expr="gte")
    depth_max = filters.NumberFilter(field_name="depth", lookup_expr="lte")

    class Meta:
        model = BackupChainLink
        fields = ("root_backup", "backup", "parent_backup", "is_intact")