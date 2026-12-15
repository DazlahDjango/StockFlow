# apps/reporting/api/views/purchase_order_summary.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingDashboardPermission
from apps.reporting.api.serializers.purchase_order_summary import PurchaseOrderSummarySerializer
from apps.reporting.api.throttles import ReportingPanelThrottle
from apps.reporting.services.dashboard import purchase_order_summary_service

__all__ = ["PurchaseOrderSummaryView"]


class PurchaseOrderSummaryView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingDashboardPermission]
    throttle_classes = [ReportingPanelThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = purchase_order_summary_service.build(request.report_scope, days=days)
        return Response(PurchaseOrderSummarySerializer(data).data)