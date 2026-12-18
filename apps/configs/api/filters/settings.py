from __future__ import annotations

import django_filters as filters

from apps.configs.models import FeatureFlag, PlatformSetting, SettingDefinition
from apps.configs.api.filters.base import SoftDeleteFilterSet, ConfigsFilterSet


class SettingDefinitionFilter(SoftDeleteFilterSet):
    key = filters.CharFilter(field_name="key", lookup_expr="iexact")
    key_contains = filters.CharFilter(field_name="key", lookup_expr="icontains")
    setting_type = filters.CharFilter(field_name="setting_type")
    scope = filters.CharFilter(field_name="scope")
    module = filters.NumberFilter(field_name="module_id")
    is_secret = filters.BooleanFilter(field_name="is_secret")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    is_deprecated = filters.BooleanFilter(field_name="is_deprecated")
    requires_restart = filters.BooleanFilter(field_name="requires_restart")
    editable_by_role = filters.CharFilter(method="filter_editable_by_role")

    class Meta:
        model = SettingDefinition
        fields = ("setting_type", "scope", "module", "is_secret", "is_enabled", "is_deprecated", "requires_restart")

    def filter_editable_by_role(self, queryset, name, value):
        return queryset.filter(editable_by__contains=[value])


class PlatformSettingFilter(ConfigsFilterSet):
    definition = filters.NumberFilter(field_name="definition_id")
    key = filters.CharFilter(field_name="definition__key", lookup_expr="iexact")
    tenant_id = filters.CharFilter(field_name="tenant_id")
    platform_only = filters.BooleanFilter(method="filter_platform_only")
    source = filters.CharFilter(field_name="source")
    updated_after = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    updated_by = filters.CharFilter(field_name="updated_by", lookup_expr="iexact")

    class Meta:
        model = PlatformSetting
        fields = ("definition", "tenant_id", "source", "updated_by")

    def filter_platform_only(self, queryset, name, value):
        if value:
            return queryset.filter(tenant_id="")
        return queryset.exclude(tenant_id="")


class FeatureFlagFilter(SoftDeleteFilterSet):
    key = filters.CharFilter(field_name="key", lookup_expr="iexact")
    key_contains = filters.CharFilter(field_name="key", lookup_expr="icontains")
    rollout = filters.CharFilter(field_name="rollout")
    is_enabled = filters.BooleanFilter(field_name="is_enabled")
    expired = filters.BooleanFilter(method="filter_expired")
    expiring_within_days = filters.NumberFilter(method="filter_expiring_within_days")
    has_tenant_allowlist = filters.BooleanFilter(method="filter_has_tenant_allowlist")
    tenant_allowed = filters.CharFilter(method="filter_tenant_allowed")

    class Meta:
        model = FeatureFlag
        fields = ("rollout", "is_enabled")

    def filter_expired(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(expires_at__isnull=False, expires_at__lt=reference)
        return queryset.filter(expires_at__isnull=True) | queryset.filter(expires_at__gte=reference)

    def filter_expiring_within_days(self, queryset, name, value):
        from apps.configs.utils import now

        cutoff = now() + __import__("datetime").timedelta(days=int(value))
        return queryset.filter(expires_at__isnull=False, expires_at__lte=cutoff)

    def filter_has_tenant_allowlist(self, queryset, name, value):
        if value:
            return queryset.exclude(tenant_allowlist=[])
        return queryset.filter(tenant_allowlist=[])

    def filter_tenant_allowed(self, queryset, name, value):
        return queryset.filter(tenant_allowlist__contains=[value])