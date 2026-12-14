# apps/reporting/services/audit/__init__.py
from apps.reporting.services.audit.report_access_audit import ReportingAudit, REPORTING_AUDIT_TARGET_PREFIX

__all__ = ["ReportingAudit", "REPORTING_AUDIT_TARGET_PREFIX"]