# apps/reporting/api/views/inventory_overview.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.inventory_overview import InventoryOverviewSerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import inventory_overview_service

__all__ = ["InventoryOverviewView"]


class InventoryOverviewView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = inventory_overview_service.build(request.report_scope, days=days)
        return Response(InventoryOverviewSerializer(data).data)