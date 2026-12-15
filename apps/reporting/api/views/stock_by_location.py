# apps/reporting/api/views/stock_by_location.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.stock_by_location import StockByLocationSerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import stock_by_location_service

__all__ = ["StockByLocationView"]


class StockByLocationView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        data = stock_by_location_service.build(request.report_scope)
        return Response(StockByLocationSerializer(data).data)