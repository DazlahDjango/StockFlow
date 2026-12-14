# apps/reporting/middleware/report_timing.py
import time

from django.utils.log import getLogger

__all__ = ["ReportTimingMiddleware"]


logger = getLogger("apps.reporting.timing")
_SLOW_THRESHOLD_MS = 1000
_HEADER_NAME = "HTTP_X_REPORT_TIMING"


class ReportTimingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        started = time.monotonic()
        response = self.get_response(request)
        duration_ms = int((time.monotonic() - started) * 1000)
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        if duration_ms >= _SLOW_THRESHOLD_MS:
            logger.warning(
                "slow report request: path=%s method=%s duration_ms=%s tenant_id=%s status=%s",
                request.path_info,
                request.method,
                duration_ms,
                tenant_id,
                getattr(response, "status_code", None),
            )
        if request.META.get(_HEADER_NAME):
            response["X-Report-Duration-Ms"] = str(duration_ms)
            if tenant_id:
                response["X-Report-Tenant"] = str(tenant_id)
        return response