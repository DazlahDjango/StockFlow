# apps/reporting/api/views/supplier_summary.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingSuppliersPermission
from apps.reporting.api.serializers.supplier_summary import SupplierPerformanceSerializer, SupplierSummarySerializer
from apps.reporting.api.throttles import ReportingDetailThrottle
from apps.reporting.services.detail import supplier_summary_service

__all__ = ["SupplierSummaryView", "SupplierPerformanceView"]


class SupplierSummaryView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSuppliersPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = supplier_summary_service.summary(request.report_scope, days=days)
        return Response(SupplierSummarySerializer(data).data)


class SupplierPerformanceView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSuppliersPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        days = 90
        limit = 10
        raw_days = request.query_params.get("days")
        raw_limit = request.query_params.get("limit")
        if raw_days:
            try:
                days = int(raw_days)
            except Exception:
                pass
        if raw_limit:
            try:
                limit = int(raw_limit)
            except Exception:
                pass
        data = supplier_summary_service.performance(request.report_scope, days=days, limit=limit)
        return Response(SupplierPerformanceSerializer(data).data)