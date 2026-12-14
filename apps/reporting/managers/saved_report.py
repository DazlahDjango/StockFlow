# apps/reporting/managers/saved_report.py
from django.db import models

from apps.reporting.querysets.saved_report import (
    SavedReportDefinitionQuerySet,
    SavedReportDefinitionTenantQuerySet,
)


class SavedReportDefinitionManager(models.Manager.from_queryset(SavedReportDefinitionQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def accessible_by(self, user):
        return self.get_queryset().accessible_by(user)


class SavedReportDefinitionTenantManager(models.Manager.from_queryset(SavedReportDefinitionTenantQuerySet)):
    def for_scope(self, scope):
        return self.get_queryset().for_scope(scope)

    def accessible_by(self, user):
        return self.get_queryset().accessible_by(user)