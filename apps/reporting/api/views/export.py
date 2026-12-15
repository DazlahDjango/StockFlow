# apps/reporting/api/views/export.py
from rest_framework import status
from rest_framework.response import Response
from apps.reporting.api.views.base import ReportingAPIView

from apps.reporting.api.permissions import (
    IsReportingAuthenticated,
    ReportingExportCreatePermission,
    ReportingExportDownloadPermission,
    ReportingExportOwnerPermission,
    ReportingExportViewPermission,
)
from apps.reporting.api.serializers.export import (
    ExportJobCreateSerializer,
    ExportJobSerializer,
    ExportJobStatusSerializer,
)
from apps.reporting.api.throttles import ReportingExportStatusThrottle, ReportingExportThrottle
from apps.reporting.services.export import export_dispatch, export_job_service

__all__ = [
    "ExportJobCreateView",
    "ExportJobListView",
    "ExportJobDetailView",
    "ExportJobStatusView",
    "ExportJobDownloadView",
    "ExportJobCancelView",
    "ExportJobDeleteView",
]


class ExportJobCreateView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportCreatePermission]
    throttle_classes = [ReportingExportThrottle]

    def post(self, request):
        serializer = ExportJobCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.validated_data
        job = export_job_service.create_for_report(
            request.report_scope,
            report_key=payload["report_key"],
            export_format=payload["format"],
            params=payload.get("params"),
            idempotency_key=payload.get("idempotency_key"),
            retention_days=payload.get("retention_days"),
        )
        export_dispatch.enqueue_export(job.pk)
        job.refresh_from_db()
        return Response(ExportJobSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class ExportJobListView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportViewPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def get(self, request):
        job_status = request.query_params.get("status") or None
        report_key = request.query_params.get("report_key") or None
        jobs = list(export_job_service.list_jobs(request.report_scope, status=job_status, report_key=report_key))
        return Response(ExportJobSerializer(jobs, many=True).data)


class ExportJobDetailView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportViewPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def get(self, request, job_id):
        job = export_job_service.get(request.report_scope, job_id)
        return Response(ExportJobSerializer(job).data)


class ExportJobStatusView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportViewPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def get(self, request, job_id):
        job = export_job_service.get(request.report_scope, job_id)
        payload = {"job_id": str(job.pk), "task_id": job.task_id or "", "status": job.status}
        return Response(ExportJobStatusSerializer(payload).data)


class ExportJobDownloadView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportDownloadPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def get(self, request, job_id):
        payload = export_job_service.download_payload(request.report_scope, job_id)
        response = Response(status=status.HTTP_200_OK)
        file_obj = payload["file"]
        response["Content-Type"] = payload["content_type"]
        response["Content-Disposition"] = f'attachment; filename="{payload["file_name"]}"'
        response["Content-Length"] = str(payload["file_size"])
        with file_obj.open("rb") as handle:
            response.content = handle.read()
        return response


class ExportJobCancelView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportOwnerPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def post(self, request, job_id):
        job = export_job_service.cancel(request.report_scope, job_id)
        export_dispatch.cancel_export_task(job.pk)
        return Response(ExportJobSerializer(job).data)


class ExportJobDeleteView(ReportingAPIView):
    permission_classes = [IsReportingAuthenticated, ReportingExportOwnerPermission]
    throttle_classes = [ReportingExportStatusThrottle]

    def delete(self, request, job_id):
        export_job_service.delete(request.report_scope, job_id)
        return Response(status=status.HTTP_204_NO_CONTENT)