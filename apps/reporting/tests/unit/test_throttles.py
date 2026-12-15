# apps/reporting/tests/unit/test_throttles.py
from apps.reporting.api.throttles import (
    ReportingActivityThrottle,
    ReportingDashboardThrottle,
    ReportingDetailThrottle,
    ReportingExportStatusThrottle,
    ReportingExportThrottle,
    ReportingMetadataThrottle,
    ReportingPanelThrottle,
    ReportingSavedReportThrottle,
    ReportingScopedThrottle,
)

__all__ = []


def test_all_throttle_scopes_prefixed():
    throttle_classes = [
        ReportingDashboardThrottle,
        ReportingPanelThrottle,
        ReportingDetailThrottle,
        ReportingExportThrottle,
        ReportingExportStatusThrottle,
        ReportingSavedReportThrottle,
        ReportingActivityThrottle,
        ReportingMetadataThrottle,
    ]
    for cls in throttle_classes:
        scope = cls.scope
        assert scope.startswith("rpt--"), f"{cls.__name__}.scope = {scope!r} must start with 'rpt--'"


def test_dashboard_throttle_scope():
    assert ReportingDashboardThrottle.scope == "rpt--dashboard"


def test_panel_throttle_scope():
    assert ReportingPanelThrottle.scope == "rpt--panel"


def test_detail_throttle_scope():
    assert ReportingDetailThrottle.scope == "rpt--detail"


def test_export_throttle_scope():
    assert ReportingExportThrottle.scope == "rpt--export"


def test_export_status_throttle_scope():
    assert ReportingExportStatusThrottle.scope == "rpt--export_status"


def test_saved_report_throttle_scope():
    assert ReportingSavedReportThrottle.scope == "rpt--saved_report"


def test_activity_throttle_scope():
    assert ReportingActivityThrottle.scope == "rpt--activity"


def test_metadata_throttle_scope():
    assert ReportingMetadataThrottle.scope == "rpt--metadata"


def test_scoped_throttle_scope_attr():
    assert ReportingScopedThrottle.scope_attr == "reporting_throttle_scope"