# apps/suppliers/services/references/reporting.py

from apps.suppliers.models import Supplier

__all__ = ["supplier_metrics", "suppliers_for_reporting"]


def suppliers_for_reporting(*, tenant, filter_set=None):
    from apps.suppliers.services.filters import apply_supplier_filters
    qs = Supplier.objects.for_tenant(tenant).active().with_aggregates()
    if filter_set is not None:
        qs = apply_supplier_filters(qs, filter_set)
    return qs


def supplier_metrics(*, tenant):
    qs = Supplier.objects.for_tenant(tenant).active()
    total = qs.count()
    active = qs.active_status().count()
    blocked = qs.blocked().count()
    archived = qs.archived().count()
    preferred = qs.filter(is_preferred=True).count()
    return {
        "total": total,
        "active": active,
        "blocked": blocked,
        "archived": archived,
        "preferred": preferred,
    }