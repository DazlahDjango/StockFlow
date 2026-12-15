# apps/reporting/api/views/low_stock.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.low_stock import LowStockSerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import low_stock_service

__all__ = ["LowStockView"]


class LowStockView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        threshold = _int(request, "threshold", 0)
        limit = _int(request, "limit", 50)
        data = low_stock_service.build(request.report_scope, threshold=threshold, limit=limit)
        return Response(LowStockSerializer(data).data)


def _int(request, name, default):
    raw = request.query_params.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
        return value if value >= 0 else default
    except Exception:
        return default