# apps/reporting/access/report_scope.py
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

from django.utils import timezone

from apps.reporting.constants import (
    REPORT_PERIOD_DEFAULT_DAYS,
    REPORT_PERIOD_MAX_DAYS,
    REPORT_PERIOD_MIN_DAYS,
    REPORT_TIMEZONE_FALLBACK,
)
from apps.reporting.validators import validate_date_range, validate_timezone

__all__ = [
    "ReportScope",
    "ReportScopeError",
    "resolve_report_timezone",
    "build_report_scope",
]


class ReportScopeError(Exception):
    pass


def resolve_report_timezone(tenant=None, explicit: Optional[str] = None) -> str:
    if explicit:
        validate_timezone(explicit)
        return explicit
    if tenant is not None:
        tz_name = getattr(tenant, "timezone", None) or getattr(getattr(tenant, "settings", None), "timezone", None)
        if tz_name:
            try:
                validate_timezone(tz_name)
                return tz_name
            except Exception:
                pass
    return REPORT_TIMEZONE_FALLBACK


@dataclass(frozen=True)
class ReportScope:
    tenant: object
    warehouse_ids: Optional[frozenset] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    timezone_name: str = REPORT_TIMEZONE_FALLBACK
    actor: Optional[object] = None
    membership: Optional[object] = None
    filters: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.tenant is None:
            raise ReportScopeError("ReportScope requires a tenant.")
        validate_timezone(self.timezone_name)
        if self.start_date is not None or self.end_date is not None:
            validate_date_range(self.start_date, self.end_date)

    @property
    def tenant_id(self):
        return getattr(self.tenant, "pk", None)

    @property
    def tz(self):
        return ZoneInfo(self.timezone_name)

    def is_warehouse_restricted(self) -> bool:
        return self.warehouse_ids is not None

    def includes_warehouse(self, warehouse_id) -> bool:
        if self.warehouse_ids is None:
            return True
        return int(warehouse_id) in self.warehouse_ids

    def to_payload(self) -> dict:
        return {
            "tenant_id": self.tenant_id,
            "warehouse_ids": sorted(self.warehouse_ids) if self.warehouse_ids is not None else None,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "timezone": self.timezone_name,
            "filters": dict(self.filters or {}),
        }

    def date_window(self):
        if self.start_date is None or self.end_date is None:
            raise ReportScopeError("ReportScope has no date window.")
        start_dt = datetime.combine(self.start_date, time.min, tzinfo=self.tz)
        end_dt = datetime.combine(self.end_date + timedelta(days=1), time.min, tzinfo=self.tz)
        return start_dt, end_dt

    def with_window(self, start_date: date, end_date: date):
        return ReportScope(
            tenant=self.tenant,
            warehouse_ids=self.warehouse_ids,
            start_date=start_date,
            end_date=end_date,
            timezone_name=self.timezone_name,
            actor=self.actor,
            membership=self.membership,
            filters=dict(self.filters or {}),
        )

    def with_filters(self, **filters):
        merged = dict(self.filters or {})
        merged.update(filters)
        return ReportScope(
            tenant=self.tenant,
            warehouse_ids=self.warehouse_ids,
            start_date=self.start_date,
            end_date=self.end_date,
            timezone_name=self.timezone_name,
            actor=self.actor,
            membership=self.membership,
            filters=merged,
        )

    def with_warehouses(self, warehouse_ids: Optional[Iterable]):
        if warehouse_ids is None:
            normalized = None
        else:
            normalized = frozenset(int(w) for w in warehouse_ids)
        return ReportScope(
            tenant=self.tenant,
            warehouse_ids=normalized,
            start_date=self.start_date,
            end_date=self.end_date,
            timezone_name=self.timezone_name,
            actor=self.actor,
            membership=self.membership,
            filters=dict(self.filters or {}),
        )


def build_report_scope(*, tenant, actor=None, membership=None, warehouse_ids=None, start_date=None, end_date=None, timezone_name=None, filters=None) -> ReportScope:
    if tenant is None:
        raise ReportScopeError("Tenant is required to build a ReportScope.")
    if start_date is None or end_date is None:
        today = timezone.localdate()
        end_date = end_date or today
        start_date = start_date or (end_date - timedelta(days=REPORT_PERIOD_DEFAULT_DAYS - 1))
    if (
        isinstance(start_date, date)
        and isinstance(end_date, date)
        and start_date <= end_date
        and (end_date - start_date).days + 1 > REPORT_PERIOD_MAX_DAYS
    ):
        raise ReportScopeError("Date window exceeds the maximum allowed period.")
    validate_date_range(start_date, end_date)
    tz_name = resolve_report_timezone(tenant=tenant, explicit=timezone_name)
    normalized_warehouses = None
    if warehouse_ids is not None:
        normalized_warehouses = frozenset(int(w) for w in warehouse_ids)
    return ReportScope(
        tenant=tenant,
        warehouse_ids=normalized_warehouses,
        start_date=start_date,
        end_date=end_date,
        timezone_name=tz_name,
        actor=actor,
        membership=membership,
        filters=dict(filters or {}),
    )