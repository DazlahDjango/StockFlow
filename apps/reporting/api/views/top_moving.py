# apps/reporting/api/views/top_moving.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.top_moving import TopMovingSerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import top_moving_service

__all__ = ["TopMovingView"]


class TopMovingView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        days = _int(request, "days", 30)
        limit = _int(request, "limit", 10)
        data = top_moving_service.build(request.report_scope, days=days, limit=limit)
        return Response(TopMovingSerializer(data).data)


def _int(request, name, default):
    raw = request.query_params.get(name)
    if raw is None:
        return default
    try:
        value = int(raw)
        return value if value >= 0 else default
    except Exception:
        return default