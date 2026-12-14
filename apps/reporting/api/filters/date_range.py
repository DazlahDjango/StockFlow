# apps/reporting/api/filters/date_range.py
import django_filters

__all__ = ["ReportDateRangeFilter", "ReportCreatedRangeFilter", "ReportOccurredRangeFilter"]


class ReportDateRangeFilter(django_filters.FilterSet):
    start_date = django_filters.DateFilter(method="filter_start_date")
    end_date = django_filters.DateFilter(method="filter_end_date")
    days = django_filters.NumberFilter(method="filter_days")

    date_field = "created_at"

    def filter_start_date(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(**{f"{self.date_field}__gte": value})

    def filter_end_date(self, queryset, name, value):
        if value is None:
            return queryset
        return queryset.filter(**{f"{self.date_field}__lte": value})

    def filter_days(self, queryset, name, value):
        if value is None or value <= 0:
            return queryset
        from datetime import timedelta
        from django.utils import timezone
        cutoff = timezone.now() - timedelta(days=value)
        return queryset.filter(**{f"{self.date_field}__gte": cutoff})


class ReportCreatedRangeFilter(ReportDateRangeFilter):
    date_field = "created_at"


class ReportOccurredRangeFilter(ReportDateRangeFilter):
    date_field = "occurred_at"