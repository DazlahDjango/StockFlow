# apps/reporting/querysets/export_job.py
from apps.reporting.querysets.base import ExportJobQuerySet, TenantExportJobQuerySet


class ReportExportJobQuerySet(ExportJobQuerySet):
    def for_format(self, export_format):
        if export_format is None:
            return self.none()
        return self.filter(format=export_format)

    def for_formats(self, formats):
        if not formats:
            return self.none()
        return self.filter(format__in=list(formats))

    def for_report_keys(self, report_keys):
        if not report_keys:
            return self.none()
        return self.filter(report_key__in=list(report_keys))

    def downloadable(self):
        return self.filter(status="completed", file__isnull=False).exclude(file="")

    def awaiting_cleanup(self, now=None):
        from django.utils import timezone
        if now is None:
            now = timezone.now()
        return self.filter(expires_at__lte=now).exclude(status="cancelled")

    def ordered_for_listing(self):
        return self.order_by("-created_at", "-id")


class ReportExportJobTenantQuerySet(TenantExportJobQuerySet, ReportExportJobQuerySet):
    pass