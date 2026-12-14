# apps/reporting/services/data/_common.py
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.utils import timezone

__all__ = ["date_bounds", "tenant_or_none", "decimal_str", "apply_warehouse_ids"]


def date_bounds(scope, *, days=30):
    start_date = getattr(scope, "start_date", None)
    end_date = getattr(scope, "end_date", None)
    tz_name = getattr(scope, "timezone_name", None) or "UTC"
    tz = ZoneInfo(tz_name)
    if start_date and end_date:
        start = timezone.make_aware(datetime.combine(start_date, time.min), tz)
        end = timezone.make_aware(datetime.combine(end_date + timedelta(days=1), time.min), tz)
        return start, end
    end = timezone.now()
    return end - timedelta(days=days), end


def tenant_or_none(scope):
    return getattr(scope, "tenant", None)


def decimal_str(value):
    from decimal import Decimal
    if value is None:
        return "0"
    if isinstance(value, Decimal):
        return str(value)
    return str(Decimal(str(value)))


def apply_warehouse_ids(queryset, scope, field="warehouse_id"):
    ids = getattr(scope, "warehouse_ids", None)
    if ids is None:
        return queryset
    if not ids:
        return queryset.none()
    return queryset.filter(**{f"{field}__in": list(ids)})