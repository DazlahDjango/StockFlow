# apps/reporting/api/views/stock_by_category.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.stock_by_category import StockByCategorySerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import stock_by_category_service

__all__ = ["StockByCategoryView"]


class StockByCategoryView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        data = stock_by_category_service.build(request.report_scope)
        return Response(StockByCategorySerializer(data).data)