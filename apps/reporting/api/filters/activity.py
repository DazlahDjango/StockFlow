# apps/reporting/api/filters/activity.py
import django_filters

__all__ = ["ActivityFeedFilter", "AuditActivityFilter"]


class ActivityFeedFilter(django_filters.FilterSet):
    source = django_filters.CharFilter(field_name="source")
    action = django_filters.CharFilter(field_name="action")
    target_type = django_filters.CharFilter(field_name="target_type")
    target_id = django_filters.CharFilter(field_name="target_id")
    actor_id = django_filters.NumberFilter(field_name="actor_id")
    is_read = django_filters.BooleanFilter(field_name="is_read")


class AuditActivityFilter(django_filters.FilterSet):
    source = django_filters.CharFilter(field_name="source")
    action = django_filters.CharFilter(field_name="action")
    target_type = django_filters.CharFilter(field_name="target_type")
    target_id = django_filters.CharFilter(field_name="target_id")
    actor_id = django_filters.NumberFilter(field_name="actor_id")