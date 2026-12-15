# apps/reporting/api/views/warehouse_utilization.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.warehouse_utilization import WarehouseUtilizationSerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import warehouse_utilization_service

__all__ = ["WarehouseUtilizationView"]


class WarehouseUtilizationView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        data = warehouse_utilization_service.build(request.report_scope)
        return Response(WarehouseUtilizationSerializer(data).data)