# apps/reporting/api/filters/export.py
import django_filters

__all__ = ["ExportJobFilter"]


class ExportJobFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    format = django_filters.CharFilter(field_name="format")
    report_key = django_filters.CharFilter(field_name="report_key")
    requested_by_id = django_filters.NumberFilter(field_name="requested_by_id")
    created_after = django_filters.DateFilter(field_name="created_at", lookup_expr="gte")
    created_before = django_filters.DateFilter(field_name="created_at", lookup_expr="lte")