# apps/reporting/managers/export_job.py
from django.db import models

from apps.reporting.querysets.export_job import (
    ReportExportJobQuerySet,
    ReportExportJobTenantQuerySet,
)


class ReportExportJobManager(models.Manager.from_queryset(ReportExportJobQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def pending(self):
        return self.get_queryset().pending()

    def running(self):
        return self.get_queryset().running()

    def terminal(self):
        return self.get_queryset().terminal()


class ReportExportJobTenantManager(models.Manager.from_queryset(ReportExportJobTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def pending(self):
        return self.get_queryset().pending()

    def running(self):
        return self.get_queryset().running()

    def terminal(self):
        return self.get_queryset().terminal()