from __future__ import annotations

import django_filters as filters

from apps.configs.models import ModuleDependency, RegisteredModule
from apps.configs.api.filters.base import ConfigsFilterSet


class RegisteredModuleFilter(ConfigsFilterSet):
    app_label = filters.CharFilter(field_name="app_label", lookup_expr="iexact")
    app_label_contains = filters.CharFilter(field_name="app_label", lookup_expr="icontains")
    verbose_name = filters.CharFilter(field_name="verbose_name", lookup_expr="icontains")
    category = filters.CharFilter(field_name="category")
    status = filters.CharFilter(field_name="status")
    is_core = filters.BooleanFilter(field_name="is_core")
    owner = filters.CharFilter(field_name="owner", lookup_expr="icontains")
    has_probe = filters.BooleanFilter(method="filter_has_probe")
    has_dependencies = filters.BooleanFilter(method="filter_has_dependencies")
    last_seen_after = filters.IsoDateTimeFilter(field_name="last_seen_at", lookup_expr="gte")
    last_seen_before = filters.IsoDateTimeFilter(field_name="last_seen_at", lookup_expr="lte")

    class Meta:
        model = RegisteredModule
        fields = ("app_label", "category", "status", "is_core", "owner")

    def filter_has_probe(self, queryset, name, value):
        if value:
            return queryset.exclude(health_probe="")
        return queryset.filter(health_probe="")

    def filter_has_dependencies(self, queryset, name, value):
        if value:
            return queryset.filter(dependencies__isnull=False).distinct()
        return queryset.filter(dependencies__isnull=True)


class ModuleDependencyFilter(ConfigsFilterSet):
    module = filters.NumberFilter(field_name="module_id")
    dependency = filters.NumberFilter(field_name="dependency_id")
    is_required = filters.BooleanFilter(field_name="is_required")

    class Meta:
        model = ModuleDependency
        fields = ("module", "dependency", "is_required")