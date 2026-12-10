# apps/suppliers/services/supplier/query.py

from django.db.models import QuerySet

from apps.suppliers.exceptions import SupplierNotFoundError
from apps.suppliers.services.filters import SupplierFilterSet, apply_supplier_filters
from apps.suppliers.models import Supplier
from apps.suppliers.services.helpers import paginate_queryset
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = [
    "get_supplier",
    "get_supplier_for_update",
    "list_suppliers",
    "lookup_suppliers",
    "search_suppliers",
    "supplier_exists",
    "supplier_summary",
]


def _base_queryset(context, *, include_deleted=False):
    qs = Supplier.objects.for_tenant(context.tenant)
    if include_deleted:
        return qs
    return qs.active()


def get_supplier(*, context, supplier_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = _base_queryset(context, include_deleted=include_deleted).with_relations().with_aggregates()
    supplier = qs.filter(pk=supplier_id).first()
    if supplier is None:
        raise SupplierNotFoundError(details={"supplier_id": str(supplier_id)})
    return supplier


def get_supplier_for_update(*, context, supplier_id):
    assert_can_view_supplier(context)
    supplier = Supplier.objects.for_tenant(context.tenant).active().select_for_update().filter(pk=supplier_id).first()
    if supplier is None:
        raise SupplierNotFoundError(details={"supplier_id": str(supplier_id)})
    return supplier


def list_suppliers(*, context, filter_set=None, page=None, page_size=None, include_deleted=False):
    assert_can_view_supplier(context)
    qs = _base_queryset(context, include_deleted=include_deleted)
    if filter_set is not None:
        qs = apply_supplier_filters(qs, filter_set)
    qs = qs.order_by_field(filter_set.sort_field if filter_set else "name", filter_set.sort_direction if filter_set else "asc")
    return paginate_queryset(qs, page=page or (filter_set.page if filter_set else 1), page_size=page_size or (filter_set.page_size if filter_set else 25))


def search_suppliers(*, context, term, limit=25):
    assert_can_view_supplier(context)
    qs = _base_queryset(context).search_suppliers(term)[: max(int(limit or 25), 1)]
    return list(qs)


def lookup_suppliers(*, context, term=None, limit=25):
    assert_can_view_supplier(context)
    qs = Supplier.objects.for_tenant(context.tenant).for_lookup()
    if term:
        from django.db.models import Q
        qs = qs.filter(Q(name__icontains=term) | Q(code__icontains=term))
    return list(qs[: max(int(limit or 25), 1)])


def supplier_exists(*, context, code=None, name=None):
    assert_can_view_supplier(context)
    qs = _base_queryset(context)
    if code:
        return qs.with_code(code).exists()
    if name:
        return qs.with_name(name).exists()
    return False


def supplier_summary(*, context, supplier_id):
    supplier = get_supplier(context=context, supplier_id=supplier_id)
    return {
        "id": str(supplier.pk),
        "code": supplier.code,
        "name": supplier.name,
        "legal_name": supplier.legal_name,
        "status": supplier.status,
        "type": supplier.type,
        "risk_level": supplier.risk_level,
        "is_preferred": supplier.is_preferred,
        "is_blocked_for_procurement": supplier.is_blocked_for_procurement,
        "currency": supplier.currency,
        "country": supplier.country,
        "tags": list(supplier.tags or []),
        "capabilities": list(supplier.capabilities or []),
        "contact_count": getattr(supplier, "contact_count", 0),
        "address_count": getattr(supplier, "address_count", 0),
        "document_count": getattr(supplier, "document_count", 0),
        "bank_account_count": getattr(supplier, "bank_account_count", 0),
        "note_count": getattr(supplier, "note_count", 0),
        "created_at": supplier.created_at.isoformat() if supplier.created_at else None,
        "updated_at": supplier.updated_at.isoformat() if supplier.updated_at else None,
    }