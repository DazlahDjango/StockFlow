# apps/reporting/querysets/saved_report.py
from django.db import models
from apps.reporting.querysets.base import SavedReportQuerySet, TenantSavedReportQuerySet


class SavedReportDefinitionQuerySet(SavedReportQuerySet):
    def for_visibility(self, visibility):
        if visibility is None:
            return self.none()
        return self.filter(visibility=visibility)

    def for_report_key(self, report_key):
        if report_key is None:
            return self.none()
        return self.filter(report_key=report_key)

    def for_report_keys(self, report_keys):
        if not report_keys:
            return self.none()
        return self.filter(report_key__in=list(report_keys))

    def for_category(self, category):
        if category is None:
            return self.none()
        return self.filter(category=category)

    def shared_with_tenant(self):
        return self.filter(visibility="tenant")

    def shared_with_role(self, role):
        if role is None:
            return self.none()
        return self.filter(visibility="role", shared_with_roles__contains=[role])

    def accessible_by(self, user):
        if user is None:
            return self.none()
        return self.filter(models.Q(owner=user) | models.Q(visibility="tenant") | models.Q(visibility="role"))

    def ordered_for_listing(self):
        return self.order_by("-created_at", "-id")


class SavedReportDefinitionTenantQuerySet(TenantSavedReportQuerySet, SavedReportDefinitionQuerySet):
    pass