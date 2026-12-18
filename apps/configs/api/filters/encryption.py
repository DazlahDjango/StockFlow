from __future__ import annotations

import django_filters as filters

from apps.configs.models import EncryptionKey, KeyProviderConfig, KeyRotation, KeyVersion
from apps.configs.api.filters.base import ConfigsFilterSet


class KeyProviderConfigFilter(ConfigsFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    provider_type = filters.CharFilter(field_name="provider_type")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_primary = filters.BooleanFilter(field_name="is_primary")
    is_healthy = filters.BooleanFilter(field_name="is_healthy")
    tenant_id = filters.CharFilter(field_name="tenant_id")
    is_global = filters.BooleanFilter(method="filter_global")
    supports_purpose = filters.CharFilter(method="filter_supports_purpose")

    class Meta:
        model = KeyProviderConfig
        fields = ("provider_type", "is_enabled", "is_primary", "is_healthy")

    def filter_global(self, queryset, name, value):
        if value:
            return queryset.filter(tenant_id="")
        return queryset.exclude(tenant_id="")

    def filter_supports_purpose(self, queryset, name, value):
        return queryset.filter(supported_purposes__contains=[value])


class EncryptionKeyFilter(ConfigsFilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    purpose = filters.CharFilter(field_name="purpose")
    algorithm = filters.CharFilter(field_name="algorithm")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("active", "active"), ("rotating", "rotating"), ("retired", "retired"), ("compromised", "compromised"), ("destroyed", "destroyed")))
    provider_config = filters.NumberFilter(field_name="provider_config_id")
    external_key_id = filters.CharFilter(field_name="external_key_id", lookup_expr="iexact")
    tenant_id = filters.CharFilter(field_name="tenant_id")
    is_global = filters.BooleanFilter(method="filter_global")
    expires_after = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="gte")
    expires_before = filters.IsoDateTimeFilter(field_name="expires_at", lookup_expr="lte")
    rotation_due = filters.BooleanFilter(method="filter_rotation_due")
    rotation_overdue = filters.BooleanFilter(method="filter_rotation_overdue")
    expiring_within_days = filters.NumberFilter(method="filter_expiring_within_days")

    class Meta:
        model = EncryptionKey
        fields = ("purpose", "algorithm", "status", "tenant_id")

    def filter_global(self, queryset, name, value):
        if value:
            return queryset.filter(tenant_id="")
        return queryset.exclude(tenant_id="")

    def filter_rotation_due(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(next_rotation_at__isnull=False, next_rotation_at__lte=reference)
        return queryset.filter(next_rotation_at__isnull=True) | queryset.filter(next_rotation_at__gt=reference)

    def filter_rotation_overdue(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(next_rotation_at__isnull=False, next_rotation_at__lt=reference)
        return queryset.exclude(next_rotation_at__isnull=False, next_rotation_at__lt=reference)

    def filter_expiring_within_days(self, queryset, name, value):
        from apps.configs.utils import now

        cutoff = now() + __import__("datetime").timedelta(days=int(value))
        return queryset.filter(expires_at__isnull=False, expires_at__lte=cutoff)


class KeyVersionFilter(ConfigsFilterSet):
    encryption_key = filters.NumberFilter(field_name="encryption_key_id")
    is_active = filters.BooleanFilter(field_name="is_active")
    is_compromised = filters.BooleanFilter(field_name="is_compromised")
    version_min = filters.NumberFilter(field_name="version_number", lookup_expr="gte")
    version_max = filters.NumberFilter(field_name="version_number", lookup_expr="lte")

    class Meta:
        model = KeyVersion
        fields = ("encryption_key", "is_active", "is_compromised")


class KeyRotationFilter(ConfigsFilterSet):
    encryption_key = filters.NumberFilter(field_name="encryption_key_id")
    trigger = filters.CharFilter(field_name="trigger")
    status = filters.CharFilter(field_name="status")
    new_version = filters.NumberFilter(field_name="new_version_id")
    rewrap_required = filters.BooleanFilter(field_name="rewrap_required")
    rewrap_pending = filters.BooleanFilter(method="filter_rewrap_pending")
    started_after = filters.IsoDateTimeFilter(field_name="started_at", lookup_expr="gte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")

    class Meta:
        model = KeyRotation
        fields = ("encryption_key", "trigger", "status", "new_version", "rewrap_required")

    def filter_rewrap_pending(self, queryset, name, value):
        if value:
            return queryset.filter(rewrap_required=True, rewrap_completed_at__isnull=True)
        return queryset.exclude(rewrap_required=True, rewrap_completed_at__isnull=True)