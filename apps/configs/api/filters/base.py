from __future__ import annotations

from typing import Any

from django.db.models import QuerySet
from django_filters import rest_framework as filters


class PlatformFilterSet(filters.FilterSet):
    created_after = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="gte")
    created_before = filters.IsoDateTimeFilter(field_name="created_at", lookup_expr="lte")
    updated_after = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="gte")
    updated_before = filters.IsoDateTimeFilter(field_name="updated_at", lookup_expr="lte")
    ordering = filters.OrderingFilter(fields=(("created_at", "created_at"), ("updated_at", "updated_at"), ("id", "id")))


class SoftDeleteFilterSet(PlatformFilterSet):
    is_deleted = filters.BooleanFilter(field_name="is_deleted")
    deleted_after = filters.IsoDateTimeFilter(field_name="deleted_at", lookup_expr="gte")
    deleted_before = filters.IsoDateTimeFilter(field_name="deleted_at", lookup_expr="lte")


class ConfigsFilterSet(filters.FilterSet):
    pass


def filter_by_boolean_param(queryset: QuerySet, param_name: str, value: str | None) -> QuerySet:
    if value is None:
        return queryset
    if value.lower() in ("1", "true", "yes", "on"):
        return queryset.filter(**{param_name: True})
    if value.lower() in ("0", "false", "no", "off"):
        return queryset.filter(**{param_name: False})
    return queryset