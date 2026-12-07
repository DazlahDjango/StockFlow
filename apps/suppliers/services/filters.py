# apps/suppliers/services/filters.py

from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable, Optional

from apps.suppliers.constants import (
    SUPPLIER_SEARCHABLE_FIELDS,
    SupplierAddressType,
    SupplierContactRole,
    SupplierDocumentStatus,
    SupplierDocumentType,
    SupplierNoteVisibility,
    SupplierPaymentTerm,
    SupplierRiskLevel,
    SupplierSortDirection,
    SupplierSortField,
    SupplierStatus,
    SupplierType,
)
from apps.suppliers.services.helpers import coerce_bool, coerce_int, coerce_list, coerce_str

__all__ = ["SupplierFilterSet", "apply_supplier_filters"]


@dataclass(frozen=True)
class SupplierFilterSet:
    tenant_id: Optional[str] = None
    status: tuple = ()
    type: tuple = ()
    risk_level: tuple = ()
    payment_term: tuple = ()
    currency: Optional[str] = None
    country: Optional[str] = None
    category_ids: tuple = ()
    tags: tuple = ()
    capabilities: tuple = ()
    is_preferred: Optional[bool] = None
    is_blocked_for_procurement: Optional[bool] = None
    is_deleted: Optional[bool] = None
    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None
    updated_from: Optional[datetime] = None
    updated_to: Optional[datetime] = None
    search: Optional[str] = None
    sort_field: str = SupplierSortField.NAME
    sort_direction: str = SupplierSortDirection.ASC
    page: int = 1
    page_size: int = 25

    @classmethod
    def from_query(cls, query):
        if not query:
            return cls()
        return cls(
            tenant_id=coerce_str(query.get("tenant_id")) or None,
            status=_as_tuple(query.get("status"), SupplierStatus.values),
            type=_as_tuple(query.get("type"), SupplierType.values),
            risk_level=_as_tuple(query.get("risk_level"), SupplierRiskLevel.values),
            payment_term=_as_tuple(query.get("payment_term"), SupplierPaymentTerm.values),
            currency=coerce_str(query.get("currency")).upper() or None,
            country=coerce_str(query.get("country")).upper() or None,
            category_ids=_as_tuple(query.getlist("category_id") if hasattr(query, "getlist") else query.get("category_id")),
            tags=_as_tuple(query.getlist("tag") if hasattr(query, "getlist") else query.get("tag")),
            capabilities=_as_tuple(query.getlist("capability") if hasattr(query, "getlist") else query.get("capability")),
            is_preferred=_optional_bool(query.get("is_preferred")),
            is_blocked_for_procurement=_optional_bool(query.get("is_blocked_for_procurement")),
            is_deleted=_optional_bool(query.get("is_deleted")),
            created_from=_parse_datetime(query.get("created_from")),
            created_to=_parse_datetime(query.get("created_to")),
            updated_from=_parse_datetime(query.get("updated_from")),
            updated_to=_parse_datetime(query.get("updated_to")),
            search=coerce_str(query.get("search")) or None,
            sort_field=coerce_str(query.get("sort_field")) or SupplierSortField.NAME,
            sort_direction=coerce_str(query.get("sort_direction")) or SupplierSortDirection.ASC,
            page=coerce_int(query.get("page"), default=1) or 1,
            page_size=coerce_int(query.get("page_size"), default=25) or 25,
        )


def _as_tuple(value, allowed=None):
    if value is None:
        return ()
    if isinstance(value, (list, tuple, set, frozenset)):
        values = [coerce_str(v) for v in value if v]
    else:
        values = [coerce_str(v) for v in str(value).split(",") if coerce_str(v)]
    if allowed is not None:
        values = [v for v in values if v in allowed]
    return tuple(values)


def _optional_bool(value):
    if value is None:
        return None
    return coerce_bool(value, default=False)


def _parse_datetime(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def apply_supplier_filters(queryset, filter_set):
    if filter_set is None:
        return queryset
    qs = queryset
    if filter_set.status:
        qs = qs.filter(status__in=list(filter_set.status))
    if filter_set.type:
        qs = qs.filter(type__in=list(filter_set.type))
    if filter_set.risk_level:
        qs = qs.filter(risk_level__in=list(filter_set.risk_level))
    if filter_set.payment_term:
        qs = qs.filter(payment_term__in=list(filter_set.payment_term))
    if filter_set.currency:
        qs = qs.filter(currency=filter_set.currency)
    if filter_set.country:
        qs = qs.filter(country=filter_set.country)
    if filter_set.category_ids:
        qs = qs.filter(categories__in=list(filter_set.category_ids)).distinct()
    if filter_set.tags:
        for tag in filter_set.tags:
            qs = qs.filter(tags__contains=[tag])
    if filter_set.capabilities:
        for capability in filter_set.capabilities:
            qs = qs.filter(capabilities__contains=[capability])
    if filter_set.is_preferred is not None:
        qs = qs.filter(is_preferred=filter_set.is_preferred)
    if filter_set.is_blocked_for_procurement is not None:
        qs = qs.filter(is_blocked_for_procurement=filter_set.is_blocked_for_procurement)
    if filter_set.is_deleted is not None:
        qs = qs.filter(is_deleted=filter_set.is_deleted)
    if filter_set.created_from is not None:
        qs = qs.filter(created_at__gte=filter_set.created_from)
    if filter_set.created_to is not None:
        qs = qs.filter(created_at__lte=filter_set.created_to)
    if filter_set.updated_from is not None:
        qs = qs.filter(updated_at__gte=filter_set.updated_from)
    if filter_set.updated_to is not None:
        qs = qs.filter(updated_at__lte=filter_set.updated_to)
    if filter_set.search:
        qs = qs.search(filter_set.search, SUPPLIER_SEARCHABLE_FIELDS)
    return qs


def _unused_reference(role: Iterable[str] = SupplierContactRole.values, address=SupplierAddressType.values, doc=SupplierDocumentStatus.values, doctype=SupplierDocumentType.values, vis=SupplierNoteVisibility.values):
    return None