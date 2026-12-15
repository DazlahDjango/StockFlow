# apps/reporting/api/views/dashboard.py
from rest_framework.response import Response

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.dashboard import DashboardCompositeSerializer
from apps.reporting.api.throttles import ReportingDashboardThrottle
from apps.reporting.api.views.base import ReportingAPIView
from apps.reporting.services.dashboard import dashboard_composite_service

__all__ = ["DashboardCompositeView"]


class DashboardCompositeView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingDashboardThrottle]

    def get(self, request):
        scope = request.report_scope
        days = self._int(request, "days", 30)
        threshold = self._int(request, "low_stock_threshold", 0)
        top_limit = self._int(request, "top_moving_limit", 10)
        activity_limit = self._int(request, "activity_limit", 20)
        data = dashboard_composite_service.build(
            scope,
            days=days,
            low_stock_threshold=threshold,
            top_moving_limit=top_limit,
            activity_limit=activity_limit,
        )
        serializer = DashboardCompositeSerializer(data)
        return Response(serializer.data)

    def _int(self, request, name, default):
        raw = request.query_params.get(name)
        if raw is None:
            return default
        try:
            value = int(raw)
            return value if value >= 0 else default
        except Exception:
            return default