# apps/reporting/api/throttles.py
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle

__all__ = [
    "ReportingScopedThrottle",
    "ReportingDashboardThrottle",
    "ReportingPanelThrottle",
    "ReportingDetailThrottle",
    "ReportingExportThrottle",
    "ReportingExportStatusThrottle",
    "ReportingSavedReportThrottle",
    "ReportingActivityThrottle",
    "ReportingMetadataThrottle",
]


class ReportingScopedThrottle(ScopedRateThrottle):
    scope_attr = "reporting_throttle_scope"

    def get_cache_key(self, request, view):
        actor = getattr(request, "reporting_actor", None)
        ident = getattr(actor, "user_id", None) if actor is not None else None
        if not ident:
            ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingDashboardThrottle(SimpleRateThrottle):
    scope = "rpt--dashboard"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        if tenant_id and user_id:
            ident = f"{tenant_id}:{user_id}"
        else:
            ident = self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingPanelThrottle(SimpleRateThrottle):
    scope = "rpt--panel"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = f"{tenant_id}:{user_id}" if tenant_id and user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingDetailThrottle(SimpleRateThrottle):
    scope = "rpt--detail"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = f"{tenant_id}:{user_id}" if tenant_id and user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingExportThrottle(SimpleRateThrottle):
    scope = "rpt--export"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = f"{tenant_id}:{user_id}" if tenant_id and user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingExportStatusThrottle(SimpleRateThrottle):
    scope = "rpt--export_status"

    def get_cache_key(self, request, view):
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = str(user_id) if user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingSavedReportThrottle(SimpleRateThrottle):
    scope = "rpt--saved_report"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = f"{tenant_id}:{user_id}" if tenant_id and user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingActivityThrottle(SimpleRateThrottle):
    scope = "rpt--activity"

    def get_cache_key(self, request, view):
        scope = getattr(request, "report_scope", None)
        tenant_id = getattr(scope, "tenant_id", None) if scope is not None else None
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = f"{tenant_id}:{user_id}" if tenant_id and user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}


class ReportingMetadataThrottle(SimpleRateThrottle):
    scope = "rpt--metadata"

    def get_cache_key(self, request, view):
        actor = getattr(request, "reporting_actor", None)
        user_id = getattr(actor, "user_id", None) if actor is not None else None
        ident = str(user_id) if user_id else self.get_ident(request)
        return self.cache_format % {"scope": self.scope, "ident": ident}