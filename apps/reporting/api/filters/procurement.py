# apps/reporting/api/filters/procurement.py
import django_filters
from django.db.models import Q

__all__ = ["PurchaseRequestFilter", "PurchaseOrderFilter", "GoodsReceiptFilter", "ApprovalFilter", "SequenceFilter", "SupplierReferenceFilter"]


class PurchaseRequestFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    requested_by_id = django_filters.NumberFilter(field_name="requested_by_id")
    preferred_supplier_id = django_filters.NumberFilter(field_name="preferred_supplier_id")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(reference__icontains=term) | Q(title__icontains=term))


class PurchaseOrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    priority = django_filters.CharFilter(field_name="priority")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")
    destination_warehouse_id = django_filters.NumberFilter(field_name="destination_warehouse_id")
    approved_by_id = django_filters.NumberFilter(field_name="approved_by_id")
    search = django_filters.CharFilter(method="filter_search")
    overdue_only = django_filters.BooleanFilter(method="filter_overdue")
    due_within_days = django_filters.NumberFilter(method="filter_due_within")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(reference__icontains=term) | Q(supplier_reference__icontains=term))

    def filter_overdue(self, queryset, name, value):
        if value is None or not value:
            return queryset
        from django.utils import timezone
        today = timezone.now().date()
        return queryset.filter(expected_delivery_date__lt=today, status__in=["approved", "partially_received"])

    def filter_due_within(self, queryset, name, value):
        if value is None or value <= 0:
            return queryset
        from datetime import timedelta
        from django.utils import timezone
        today = timezone.now().date()
        cutoff = today + timedelta(days=value)
        return queryset.filter(expected_delivery_date__gte=today, expected_delivery_date__lte=cutoff, status__in=["approved", "partially_received"])


class GoodsReceiptFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    purchase_order_id = django_filters.NumberFilter(field_name="purchase_order_id")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")
    warehouse_id = django_filters.NumberFilter(field_name="warehouse_id")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(reference__icontains=term) | Q(tracking_number__icontains=term))


class ApprovalFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    target_type = django_filters.CharFilter(field_name="target_type")
    assigned_to_id = django_filters.NumberFilter(field_name="assigned_to_id")
    required_role = django_filters.CharFilter(field_name="required_role")
    due_within_hours = django_filters.NumberFilter(method="filter_due_within")

    def filter_due_within(self, queryset, name, value):
        if value is None or value <= 0:
            return queryset
        from datetime import timedelta
        from django.utils import timezone
        now = timezone.now()
        cutoff = now + timedelta(hours=value)
        return queryset.filter(status="pending", due_at__gte=now, due_at__lte=cutoff)


class SequenceFilter(django_filters.FilterSet):
    scope = django_filters.CharFilter(field_name="scope")
    is_active = django_filters.BooleanFilter(field_name="is_active")
    reset_policy = django_filters.CharFilter(field_name="reset_policy")
    search = django_filters.CharFilter(method="filter_search")

    def filter_search(self, queryset, name, value):
        term = (value or "").strip()
        if not term:
            return queryset
        return queryset.filter(Q(name__icontains=term) | Q(prefix__icontains=term))


class SupplierReferenceFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name="status")
    purchase_order_id = django_filters.NumberFilter(field_name="purchase_order_id")
    supplier_id = django_filters.NumberFilter(field_name="supplier_id")