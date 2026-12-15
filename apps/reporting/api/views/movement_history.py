# apps/reporting/api/views/movement_history.py
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import IsReportingAuthenticated, ReportingMovementPermission
from apps.reporting.api.serializers.movement_history import MovementHistorySerializer, MovementSummarySerializer
from apps.reporting.api.throttles import ReportingDetailThrottle
from apps.reporting.services.detail import movement_history_service

__all__ = ["MovementHistoryListView", "MovementSummaryView"]


class MovementHistoryListView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingMovementPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        params = request.query_params
        queryset = movement_history_service.build(
            request.report_scope,
            product_id=_int(params.get("product_id")),
            warehouse_id=_int(params.get("warehouse_id")),
            movement_type=params.get("movement_type") or None,
            direction=params.get("direction") or None,
            reference_type=params.get("reference_type") or None,
            reason_id=_int(params.get("reason_id")),
            days=_int(params.get("days")),
        )
        data = (
            queryset.values(
                "id", "product_id", "warehouse_id", "movement_type", "direction",
                "reference_type", "reference_id", "reason_id", "quantity", "occurred_at",
            )
            if hasattr(queryset, "values")
            else queryset
        )
        return Response(MovementHistorySerializer(data, many=True).data)


class MovementSummaryView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingMovementPermission]
    throttle_classes = [ReportingDetailThrottle]

    def get(self, request):
        raw = request.query_params.get("days")
        try:
            days = int(raw) if raw else 30
        except Exception:
            days = 30
        data = movement_history_service.summary(request.report_scope, days=days)
        return Response(MovementSummarySerializer(data).data)


def _int(value):
    if value is None:
        return None
    try:
        return int(value)
    except Exception:
        return None