# apps/reporting/tests/factories/scope.py
from datetime import timedelta

from django.utils import timezone

from apps.reporting.access.report_scope import build_report_scope

__all__ = ["make_scope", "make_scope_for"]


def make_scope(tenant, actor=None, *, warehouse_ids=None, days=30, start_date=None, end_date=None, timezone_name=None, filters=None):
    if end_date is None:
        end_date = timezone.localdate()
    if start_date is None:
        start_date = end_date - timedelta(days=days - 1)
    return build_report_scope(
        tenant=tenant,
        actor=actor,
        membership=None,
        warehouse_ids=list(warehouse_ids) if warehouse_ids is not None else None,
        start_date=start_date,
        end_date=end_date,
        timezone_name=timezone_name or getattr(tenant, "timezone", None) or "UTC",
        filters=filters or {},
    )


def make_scope_for(tenant, actor, **kwargs):
    return make_scope(tenant, actor, **kwargs)