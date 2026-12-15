# apps/reporting/api/views/saved_report.py
from rest_framework import status
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import (
    IsReportingAuthenticated,
    ReportingSavedReportOwnerPermission,
    ReportingSavedReportPermission,
)
from apps.reporting.api.serializers.saved_report import (
    SavedReportCreateSerializer,
    SavedReportSerializer,
    SavedReportShareSerializer,
    SavedReportUpdateSerializer,
)
from apps.reporting.api.throttles import ReportingSavedReportThrottle
from apps.reporting.services.saved_report import saved_report_service

__all__ = [
    "SavedReportListCreateView",
    "SavedReportDetailView",
    "SavedReportShareView",
    "SavedReportUnshareView",
    "SavedReportSetDefaultView",
    "SavedReportRunView",
]


class SavedReportListCreateView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def get(self, request):
        report_key = request.query_params.get("report_key") or None
        category = request.query_params.get("category") or None
        visibility = request.query_params.get("visibility") or None
        saved = list(saved_report_service.list_saved(
            request.report_scope,
            report_key=report_key,
            category=category,
            visibility=visibility,
        ))
        return Response(SavedReportSerializer(saved, many=True).data)

    def post(self, request):
        serializer = SavedReportCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        saved = saved_report_service.create(
            request.report_scope,
            report_key=payload["report_key"],
            name=payload["name"],
            description=payload.get("description", ""),
            category=payload.get("category", ""),
            visibility=payload.get("visibility", "private"),
            parameters=payload.get("parameters"),
            filters=payload.get("filters"),
            is_default=payload.get("is_default", False),
            shared_with_roles=payload.get("shared_with_roles"),
        )
        return Response(SavedReportSerializer(saved).data, status=status.HTTP_201_CREATED)


class SavedReportDetailView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportOwnerPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def get(self, request, saved_report_id):
        saved = saved_report_service.get(request.report_scope, saved_report_id)
        return Response(SavedReportSerializer(saved).data)

    def patch(self, request, saved_report_id):
        serializer = SavedReportUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        saved = saved_report_service.update(request.report_scope, saved_report_id, **serializer.validated_data)
        return Response(SavedReportSerializer(saved).data)

    def delete(self, request, saved_report_id):
        saved_report_service.delete(request.report_scope, saved_report_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SavedReportShareView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportOwnerPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def post(self, request, saved_report_id):
        serializer = SavedReportShareSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        saved = saved_report_service.share(request.report_scope, saved_report_id, roles=serializer.validated_data.get("roles"))
        return Response(SavedReportSerializer(saved).data)


class SavedReportUnshareView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportOwnerPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def post(self, request, saved_report_id):
        saved = saved_report_service.unshare(request.report_scope, saved_report_id)
        return Response(SavedReportSerializer(saved).data)


class SavedReportSetDefaultView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportOwnerPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def post(self, request, saved_report_id):
        saved = saved_report_service.set_default(request.report_scope, saved_report_id)
        return Response(SavedReportSerializer(saved).data)


class SavedReportRunView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingSavedReportOwnerPermission]
    throttle_classes = [ReportingSavedReportThrottle]

    def post(self, request, saved_report_id):
        result = saved_report_service.run(request.report_scope, saved_report_id)
        return Response({"result": result})