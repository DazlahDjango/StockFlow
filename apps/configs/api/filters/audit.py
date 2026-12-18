from __future__ import annotations

import django_filters as filters

from apps.configs.models import PlatformAuditEvent
from apps.configs.api.filters.base import ConfigsFilterSet


class PlatformAuditEventFilter(ConfigsFilterSet):
    action = filters.CharFilter(field_name="action", lookup_expr="iexact")
    action_contains = filters.CharFilter(field_name="action", lookup_expr="icontains")
    action_prefix = filters.CharFilter(field_name="action", lookup_expr="istartswith")
    actions = filters.MultipleChoiceFilter(field_name="action", choices=((None, None),)) if False else filters.CharFilter(method="filter_actions")
    actor_id = filters.CharFilter(field_name="actor_id", lookup_expr="iexact")
    actor_type = filters.CharFilter(field_name="actor_type")
    outcome = filters.CharFilter(field_name="outcome")
    severity = filters.CharFilter(field_name="severity")
    source = filters.CharFilter(field_name="source")
    target_type = filters.CharFilter(field_name="target_type")
    target_id = filters.CharFilter(field_name="target_id")
    correlation_id = filters.CharFilter(field_name="correlation_id")
    ip = filters.CharFilter(field_name="ip")
    occurred_after = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="gte")
    occurred_before = filters.IsoDateTimeFilter(field_name="occurred_at", lookup_expr="lte")
    sequence_min = filters.NumberFilter(field_name="sequence", lookup_expr="gte")
    sequence_max = filters.NumberFilter(field_name="sequence", lookup_expr="lte")

    class Meta:
        model = PlatformAuditEvent
        fields = ("action", "actor_id", "actor_type", "outcome", "severity", "source", "target_type", "target_id", "correlation_id")

    def filter_actions(self, queryset, name, value):
        if not value:
            return queryset
        actions = [item.strip() for item in value.split(",") if item.strip()]
        return queryset.filter(action__in=actions)