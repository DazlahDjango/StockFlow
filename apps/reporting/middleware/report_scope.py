# apps/reporting/middleware/report_scope.py
from datetime import date

from django.http import JsonResponse
from django.utils import timezone

from apps.accounts.access.actor import ActorResolver
from apps.reporting.access.report_scope import ReportScopeError, build_report_scope
from apps.reporting.constants import REPORT_PERIOD_DEFAULT_DAYS, REPORT_TIMEZONE_FALLBACK
from apps.reporting.services.access.warehouse_scope import resolve_actor_warehouse_ids

__all__ = ["ReportScopeMiddleware"]


_WAREHOUSE_HEADERS = ("HTTP_X_WAREHOUSE_IDS", "HTTP_X_WAREHOUSE_ID")
_SCOPE_EXEMPT_PREFIXES = (
    "/admin/",
    "/health",
    "/schema",
    "/docs",
    "/api/schema",
    "/api/docs",
)


def _parse_iso_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except Exception:
        return None


def _parse_warehouse_ids(request):
    raw_header = None
    for header in _WAREHOUSE_HEADERS:
        value = request.META.get(header)
        if value:
            raw_header = value
            break
    raw_query = request.GET.get("warehouse_ids")
    raw = raw_header or raw_query
    if not raw:
        return None
    if isinstance(raw, (list, tuple)):
        parts = list(raw)
    else:
        parts = [p for p in str(raw).replace(";", ",").split(",") if p.strip()]
    ids = []
    for part in parts:
        try:
            ids.append(int(str(part).strip()))
        except Exception:
            return None
    return frozenset(ids) if ids else None


def _resolve_timezone_name(tenant, request):
    header = request.META.get("HTTP_X_TIMEZONE") or request.GET.get("timezone")
    if header:
        return header
    if tenant is not None:
        tz_name = getattr(tenant, "timezone", None) or getattr(getattr(tenant, "settings", None), "timezone", None)
        if tz_name:
            return tz_name
    return REPORT_TIMEZONE_FALLBACK


def _resolve_date_window(request):
    start = _parse_iso_date(request.GET.get("start_date"))
    end = _parse_iso_date(request.GET.get("end_date"))
    if start is None and end is None:
        return None, None
    if start is None:
        end = end or timezone.localdate()
        start = end - timezone.timedelta(days=REPORT_PERIOD_DEFAULT_DAYS - 1)
    if end is None:
        end = timezone.localdate()
    return start, end


def _intersect_with_actor_warehouses(warehouse_ids, actor, tenant_id):
    assigned = resolve_actor_warehouse_ids(actor, tenant_id)
    if assigned is None:
        return warehouse_ids
    allowed = frozenset(int(w) for w in assigned)
    if warehouse_ids is None:
        return allowed
    return frozenset(int(w) for w in warehouse_ids) & allowed


class ReportScopeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.report_scope = None
        if self._is_exempt(request.path_info):
            return self.get_response(request)
        tenant = getattr(request, "tenant", None)
        if tenant is None:
            return self.get_response(request)
        actor = ActorResolver.resolve(request)
        request.reporting_actor = actor
        start_date, end_date = _resolve_date_window(request)
        warehouse_ids = _intersect_with_actor_warehouses(_parse_warehouse_ids(request), actor, tenant.pk)
        timezone_name = _resolve_timezone_name(tenant, request)
        try:
            scope = build_report_scope(
                tenant=tenant,
                actor=actor,
                membership=getattr(request, "tenant_membership", None),
                warehouse_ids=list(warehouse_ids) if warehouse_ids is not None else None,
                start_date=start_date,
                end_date=end_date,
                timezone_name=timezone_name,
                filters={k: v for k, v in request.GET.items() if k not in ("start_date", "end_date", "warehouse_ids", "timezone")},
            )
        except ReportScopeError as exc:
            return self._denied("report_scope_invalid", str(exc), status=400)
        except Exception as exc:
            return self._denied("report_scope_invalid", f"{exc.__class__.__name__}: {exc}", status=400)
        request.report_scope = scope
        return self.get_response(request)

    def _is_exempt(self, path):
        return any(path.startswith(prefix) for prefix in _SCOPE_EXEMPT_PREFIXES)

    def _denied(self, code, message, status=400):
        return JsonResponse({"error": {"code": code, "message": message, "status": status}}, status=status)