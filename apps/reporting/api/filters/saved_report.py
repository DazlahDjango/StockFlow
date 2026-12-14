# apps/reporting/api/filters/saved_report.py
import django_filters

__all__ = ["SavedReportFilter"]


class SavedReportFilter(django_filters.FilterSet):
    report_key = django_filters.CharFilter(field_name="report_key")
    category = django_filters.CharFilter(field_name="category")
    visibility = django_filters.CharFilter(field_name="visibility")
    owner_id = django_filters.NumberFilter(field_name="owner_id")
    is_default = django_filters.BooleanFilter(field_name="is_default")