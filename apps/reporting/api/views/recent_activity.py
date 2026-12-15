# apps/reporting/api/views/recent_activity.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.recent_activity import RecentActivitySerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import recent_activity_service

__all__ = ["RecentActivityPanelView"]


class RecentActivityPanelView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        raw = request.query_params.get("limit")
        try:
            limit = int(raw) if raw else 20
        except Exception:
            limit = 20
        data = recent_activity_service.build(request.report_scope, limit=limit)
        return Response(RecentActivitySerializer(data).data)