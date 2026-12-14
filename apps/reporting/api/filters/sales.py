# apps/reporting/api/filters/sales.py
import django_filters
from django.db.models import Q

__all__ = ["SalesOrderFilter", "SalesApprovalFilter", "CancellationFilter", "ReservationFilter", "FulfilmentFilter", "DispatchFilter", "ReturnOrderFilter", "CustomerFilter", "SalesNoteFilter", "SalesPolicyFilter"]


class SalesOrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    priority = django_filters.CharFilter(field_name="priority")
    source = django_filters.CharFilter(field_name="source")
    customer_id = django_filters.NumberFilter(field_name="customer_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    approval_status = django_filters.CharFilter(field_name="approval_status")
    search = django_filters.CharFilter(method="filter_search")
    overdue_only = django_filters.BooleanFilter(method="filter_overdue")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(reference__icontains=term) | Q(customer_name__icontains=term))

    def filter_overdue(self, queryset, name, value):
        if not value:
            return queryset
        from django.utils import timezone
        today = timezone.now()
        return queryset.filter(expected_dispatch_at__lt=today).exclude(status__in=["completed", "cancelled", "returned", "expired"])


class SalesApprovalFilter(django_filters.FilterSet):
    approval_status = django_filters.CharFilter(field_name="approval_status")
    status = django_filters.CharFilter(field_name="status")


class CancellationFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    reason = django_filters.CharFilter(field_name="reason")


class ReservationFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    product_id = django_filters.NumberFilter(field_name="product_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    reference_type = django_filters.CharFilter(field_name="reference_type")


class FulfilmentFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")


class DispatchFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    carrier = django_filters.CharFilter(field_name="carrier")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")


class ReturnOrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    reason = django_filters.CharFilter(field_name="reason")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")


class CustomerFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    tier = django_filters.CharFilter(field_name="tier")
    customer_type = django_filters.CharFilter(field_name="customer_type")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(customer_number__icontains=term))


class SalesNoteFilter(django_filters.FilterSet):
    note_type = django_filters.CharFilter(field_name="note_type")
    visibility = django_filters.CharFilter(field_name="visibility")
    pinned = django_filters.BooleanFilter(field_name="pinned")


class SalesPolicyFilter(django_filters.FilterSet):
    is_enabled = django_filters.BooleanFilter(field_name="is_enabled")
    group = django_filters.CharFilter(field_name="group")