# apps/reporting/api/views/stock_summary.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.stock_summary import StockSummarySerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import stock_summary_service

__all__ = ["StockSummaryView"]


class StockSummaryView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = stock_summary_service.build(request.report_scope, days=days)
        return Response(StockSummarySerializer(data).data)