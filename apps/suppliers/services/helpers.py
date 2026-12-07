# apps/suppliers/services/helpers.py

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import QuerySet

from apps.suppliers.constants import (
    SUPPLIER_DEFAULT_PAGE_SIZE,
    SUPPLIER_MAX_PAGE_SIZE,
)
from apps.suppliers.validators import normalize_slug, normalize_text

__all__ = [
    "build_supplier_snapshot",
    "coerce_bool",
    "coerce_dict",
    "coerce_int",
    "coerce_list",
    "coerce_str",
    "diff_snapshots",
    "extract_actor_metadata",
    "normalize_code",
    "normalize_email",
    "normalize_phone",
    "normalize_slug_value",
    "paginate_queryset",
    "resolve_tenant_id",
    "safe_int",
]


def _serialize_for_diff(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (list, dict, tuple)):
        return value
    if isinstance(value, (str, int, float, bool, type(None))):
        return value
    return str(value)


def build_supplier_snapshot(instance):
    if instance is None:
        return None
    return {
        field.attname: _serialize_for_diff(getattr(instance, field.attname, None))
        for field in instance._meta.concrete_fields
    }


def diff_snapshots(before, after):
    if before is None and after is None:
        return {}
    if before is None:
        return {"after": after}
    if after is None:
        return {"before": before}
    changed = {}
    for key, before_value in before.items():
        after_value = after.get(key)
        if before_value != after_value:
            changed[key] = {"before": before_value, "after": after_value}
    for key, after_value in after.items():
        if key not in before:
            changed[key] = {"before": None, "after": after_value}
    return changed


def extract_actor_metadata(actor):
    if actor is None:
        return {}
    return {
        "actor_id": getattr(actor, "user_id", ""),
        "actor_email": getattr(actor, "email", ""),
        "actor_role_codes": list(getattr(actor, "role_codes", frozenset())),
        "actor_ip": getattr(actor, "ip_address", ""),
        "actor_user_agent": getattr(actor, "user_agent", ""),
        "auth_method": getattr(actor, "auth_method", "jwt"),
    }


def coerce_str(value, *, default="", strip=True, lowercase=False):
    if value is None:
        return default
    text = str(value)
    if strip:
        text = text.strip()
    if lowercase:
        text = text.lower()
    return text


def coerce_bool(value, *, default=False):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in {"true", "1", "yes", "y", "on"}:
        return True
    if text in {"false", "0", "no", "n", "off", ""}:
        return False
    return default


def coerce_int(value, *, default=None):
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def safe_int(value, *, default=0):
    result = coerce_int(value, default=default)
    return result if result is not None else default


def coerce_dict(value, *, default=None):
    if value is None:
        return dict(default or {})
    if isinstance(value, dict):
        return dict(value)
    return dict(default or {})


def coerce_list(value, *, default=None):
    if value is None:
        return list(default or [])
    if isinstance(value, (list, tuple, set, frozenset)):
        return list(value)
    return list(default or [])


def normalize_code(value):
    return normalize_text(value).upper()


def normalize_email(value):
    return normalize_text(value).lower()


def normalize_phone(value):
    return normalize_text(value)


def normalize_slug_value(value):
    return normalize_slug(value)


def resolve_tenant_id(tenant):
    if tenant is None:
        return None
    return getattr(tenant, "pk", None)


def paginate_queryset(queryset, *, page=None, page_size=None):
    if not isinstance(queryset, QuerySet):
        raise TypeError("paginate_queryset expects a QuerySet")
    size = safe_int(page_size, default=SUPPLIER_DEFAULT_PAGE_SIZE)
    if size <= 0:
        size = SUPPLIER_DEFAULT_PAGE_SIZE
    size = min(size, SUPPLIER_MAX_PAGE_SIZE)
    paginator = Paginator(queryset, size)
    try:
        page_obj = paginator.page(page or 1)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj