# apps/reporting/api/views/sales_summary.py
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingSalesPermission
from apps.reporting.api.serializers.sales_summary import SalesPipelineSerializer, SalesSummarySerializer
from apps.reporting.api.throttles import ReportingDetailThrottle
from apps.reporting.services.detail import sales_summary_service

__all__ = ["SalesSummaryView", "SalesPipelineView"]


class SalesSummaryView(APIView):
    permission_classes = [IsReportingAuthenticated, ReportingSalesPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = sales_summary_service.summary(request.report_scope, days=days)
        return Response(SalesSummarySerializer(data).data)


class SalesPipelineView(APIView):
    permission_classes = [IsReportingAuthenticated, ReportingSalesPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = sales_summary_service.pipeline(request.report_scope, days=days)
        return Response(SalesPipelineSerializer(data).data)