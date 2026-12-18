from __future__ import annotations

import django_filters as filters

from apps.configs.models import MitigationAction, Risk, RiskAssessment, RiskSignal
from apps.configs.api.filters.base import SoftDeleteFilterSet, ConfigsFilterSet


class RiskFilter(SoftDeleteFilterSet):
    category = filters.CharFilter(field_name="category")
    severity = filters.CharFilter(field_name="severity")
    status = filters.CharFilter(field_name="status")
    statuses = filters.MultipleChoiceFilter(field_name="status", choices=(("open", "open"), ("mitigating", "mitigating"), ("mitigated", "mitigated"), ("accepted", "accepted"), ("closed", "closed")))
    signal_type = filters.CharFilter(field_name="signal_type")
    owner_id = filters.CharFilter(field_name="owner_id")
    is_auto_generated = filters.BooleanFilter(field_name="is_auto_generated")
    score_min = filters.NumberFilter(field_name="score", lookup_expr="gte")
    score_max = filters.NumberFilter(field_name="score", lookup_expr="lte")
    likelihood_min = filters.NumberFilter(field_name="likelihood", lookup_expr="gte")
    likelihood_max = filters.NumberFilter(field_name="likelihood", lookup_expr="lte")
    impact_min = filters.NumberFilter(field_name="impact", lookup_expr="gte")
    impact_max = filters.NumberFilter(field_name="impact", lookup_expr="lte")
    high_or_critical = filters.BooleanFilter(method="filter_high_or_critical")
    review_due = filters.BooleanFilter(method="filter_review_due")
    title_contains = filters.CharFilter(field_name="title", lookup_expr="icontains")

    class Meta:
        model = Risk
        fields = ("category", "severity", "status", "signal_type", "owner_id", "is_auto_generated")

    def filter_high_or_critical(self, queryset, name, value):
        if value:
            return queryset.filter(severity__in=("high", "critical"))
        return queryset.exclude(severity__in=("high", "critical"))

    def filter_review_due(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(review_at__isnull=False, review_at__lte=reference)
        return queryset.filter(review_at__isnull=True) | queryset.filter(review_at__gt=reference)


class RiskSignalFilter(ConfigsFilterSet):
    signal_type = filters.CharFilter(field_name="signal_type")
    risk = filters.NumberFilter(field_name="risk_id")
    severity = filters.CharFilter(field_name="severity")
    is_active = filters.BooleanFilter(field_name="is_active")
    raised_after = filters.IsoDateTimeFilter(field_name="raised_at", lookup_expr="gte")
    raised_before = filters.IsoDateTimeFilter(field_name="raised_at", lookup_expr="lte")
    correlation_id = filters.CharFilter(field_name="correlation_id")

    class Meta:
        model = RiskSignal
        fields = ("signal_type", "risk", "severity", "is_active")


class RiskAssessmentFilter(ConfigsFilterSet):
    trigger = filters.CharFilter(field_name="trigger")
    status = filters.CharFilter(field_name="status")
    overall_severity = filters.CharFilter(field_name="overall_severity")
    posture_changed = filters.BooleanFilter(field_name="posture_changed")
    has_open_risks = filters.BooleanFilter(method="filter_has_open_risks")
    assessed_after = filters.IsoDateTimeFilter(field_name="assessed_at", lookup_expr="gte")
    assessed_before = filters.IsoDateTimeFilter(field_name="assessed_at", lookup_expr="lte")

    class Meta:
        model = RiskAssessment
        fields = ("trigger", "status", "overall_severity", "posture_changed")

    def filter_has_open_risks(self, queryset, name, value):
        if value:
            return queryset.filter(open_risk_count__gt=0)
        return queryset.filter(open_risk_count=0)


class MitigationActionFilter(ConfigsFilterSet):
    risk = filters.NumberFilter(field_name="risk_id")
    status = filters.CharFilter(field_name="status")
    owner_id = filters.CharFilter(field_name="owner_id")
    overdue = filters.BooleanFilter(method="filter_overdue")
    due_after = filters.IsoDateTimeFilter(field_name="due_at", lookup_expr="gte")
    due_before = filters.IsoDateTimeFilter(field_name="due_at", lookup_expr="lte")
    completed_after = filters.IsoDateTimeFilter(field_name="completed_at", lookup_expr="gte")

    class Meta:
        model = MitigationAction
        fields = ("risk", "status", "owner_id")

    def filter_overdue(self, queryset, name, value):
        from apps.configs.utils import now

        reference = now()
        if value:
            return queryset.filter(status__in=("open", "in_progress"), due_at__isnull=False, due_at__lt=reference)
        return queryset.exclude(status__in=("open", "in_progress"), due_at__isnull=False, due_at__lt=reference)