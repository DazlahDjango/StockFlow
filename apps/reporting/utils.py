# apps/reporting/utils.py
import re
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.utils import timezone

__all__ = [
    "parse_iso_date",
    "to_date_bounds",
    "to_datetime_bounds",
    "row_count",
    "decimal_str",
    "safe_filename",
    "export_filename",
    "chunked",
    "first_or_none",
    "as_list",
    "scope_payload",
]


_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def parse_iso_date(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except Exception:
        return None


def to_date_bounds(scope, *, days=30):
    start_date = getattr(scope, "start_date", None)
    end_date = getattr(scope, "end_date", None)
    if start_date and end_date:
        return start_date, end_date
    end = timezone.localdate()
    return end - timedelta(days=days - 1), end


def to_datetime_bounds(scope, *, days=30):
    start_date, end_date = to_date_bounds(scope, days=days)
    tz_name = getattr(scope, "timezone_name", None) or "UTC"
    tz = ZoneInfo(tz_name)
    start = timezone.make_aware(datetime.combine(start_date, time.min), tz)
    end = timezone.make_aware(datetime.combine(end_date + timedelta(days=1), time.min), tz)
    return start, end


def row_count(result):
    if result is None:
        return 0
    if isinstance(result, (str, bytes)):
        return 1
    if isinstance(result, dict):
        for key in ("rows", "items", "results", "series", "segments", "data"):
            value = result.get(key)
            if isinstance(value, (list, tuple)):
                return len(value)
        return 1
    if isinstance(result, (list, tuple, set)):
        return len(result)
    if hasattr(result, "count") and callable(getattr(result, "count")):
        try:
            return int(result.count())
        except Exception:
            return 0
    return 1


def decimal_str(value):
    if value is None:
        return "0"
    if isinstance(value, Decimal):
        return str(value)
    return str(Decimal(str(value)))


def safe_filename(name, *, fallback="export", max_length=255):
    base = _SAFE_FILENAME_RE.sub("_", str(name or "").strip()) or fallback
    return base[:max_length]


def export_filename(report_key, export_format, *, prefix="report", timestamp=None):
    ts = timestamp or timezone.now().strftime("%Y%m%d_%H%M%S")
    if isinstance(ts, datetime):
        ts = ts.strftime("%Y%m%d_%H%M%S")
    key = safe_filename(report_key.replace(".", "_") if report_key else "report", fallback="report")
    fmt = str(export_format or "csv").lower()
    return f"{prefix}_{key}_{ts}.{fmt}"


def chunked(iterable, size=500):
    if size <= 0:
        raise ValueError("size must be positive.")
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) >= size:
            yield batch
            batch = []
    if batch:
        yield batch


def first_or_none(queryset):
    if queryset is None:
        return None
    iterator = iter(queryset)
    try:
        return next(iterator)
    except StopIteration:
        return None


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, (tuple, set, frozenset)):
        return list(value)
    if hasattr(value, "__iter__") and not isinstance(value, (str, bytes, dict)):
        return list(value)
    return [value]


def scope_payload(scope):
    if scope is None:
        return None
    return scope.to_payload()