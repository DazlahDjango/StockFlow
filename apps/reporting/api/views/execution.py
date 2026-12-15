# apps/reporting/api/views/execution.py
import time

from rest_framework.response import Response

from apps.accounts.access.actor import ActorResolver
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingReportKeyPermission
from apps.reporting.api.serializers.execution import ReportRunSerializer
from apps.reporting.api.throttles import ReportingMetadataThrottle
from apps.reporting.services.access.resolver import resolve_definition
from apps.reporting.services.execution import report_executor

__all__ = ["ReportRunView"]


class ReportRunView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingReportKeyPermission]
    throttle_classes = [ReportingMetadataThrottle]

    def post(self, request):
        serializer = ReportRunSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        report_key = payload["report_key"]
        params = payload.get("params") or {}
        started = time.monotonic()
        result = report_executor.run_report(
            request.report_scope,
            report_key,
            params=params,
            actor=ActorResolver.resolve(request),
        )
        body = {"report_key": report_key, "result": result}
        if payload.get("include_meta"):
            definition = resolve_definition(report_key)
            body["meta"] = {
                "label": definition.label,
                "category": definition.category,
                "warehouse_scope": definition.warehouse_scope,
                "duration_ms": int((time.monotonic() - started) * 1000),
            }
        return Response(body)