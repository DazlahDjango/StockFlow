# apps/reporting/tests/services/audit/test_reporting_audit.py
import pytest

from apps.common.constants import AuditAction
from apps.common.models import AuditEvent
from apps.reporting.services.audit import (
    REPORTING_AUDIT_TARGET_PREFIX,
    ReportingAudit,
)

__all__ = []


def test_audit_target_prefix():
    assert REPORTING_AUDIT_TARGET_PREFIX == "reporting"


def test_audit_target_constants():
    assert ReportingAudit.TARGET_SNAPSHOT == "reporting.snapshot"
    assert ReportingAudit.TARGET_AGGREGATE == "reporting.aggregate"
    assert ReportingAudit.TARGET_ACTIVITY_FEED == "reporting.activity_feed"
    assert ReportingAudit.TARGET_EXPORT_JOB == "reporting.export_job"
    assert ReportingAudit.TARGET_SAVED_REPORT == "reporting.saved_report"
    assert ReportingAudit.TARGET_REPORT_RUN == "reporting.report_run"
    assert ReportingAudit.TARGET_REPORT == "reporting.report"
    assert ReportingAudit.TARGET_SETTINGS == "reporting.settings"
    assert ReportingAudit.TARGET_QUOTA == "reporting.quota"


def test_resolve_action_known_codes():
    assert ReportingAudit._resolve_action("reporting.snapshot_created") == AuditAction.CREATE
    assert ReportingAudit._resolve_action("reporting.snapshot_updated") == AuditAction.UPDATE
    assert ReportingAudit._resolve_action("reporting.snapshot_reconciled") == AuditAction.POST
    assert ReportingAudit._resolve_action("reporting.export_job_completed") == AuditAction.EXPORT
    assert ReportingAudit._resolve_action("reporting.export_job_cancelled") == AuditAction.CANCEL
    assert ReportingAudit._resolve_action("reporting.saved_report_deleted") == AuditAction.SOFT_DELETE
    assert ReportingAudit._resolve_action("reporting.saved_report_restored") == AuditAction.RESTORE
    assert ReportingAudit._resolve_action("reporting.activity_feed_pruned") == AuditAction.SOFT_DELETE


def test_resolve_action_unknown_code_defaults_to_update():
    assert ReportingAudit._resolve_action("reporting.something_unknown") == AuditAction.UPDATE


def test_base_metadata_shape():
    metadata = ReportingAudit._base_metadata("reporting.snapshot_created", {"rows": 5})
    assert metadata == {"reporting_event": "reporting.snapshot_created", "rows": 5}


def test_base_metadata_no_extra():
    metadata = ReportingAudit._base_metadata("reporting.snapshot_created", None)
    assert metadata == {"reporting_event": "reporting.snapshot_created"}


def test_record_creates_audit_event(db, tenant, owner_user):
    event = ReportingAudit.record(
        event_code="reporting.snapshot_created",
        actor=owner_user,
        tenant=tenant,
        target_type="reporting.snapshot",
        target_id="2026-01-15",
        metadata={"rows": 3},
    )
    assert event.pk is not None
    assert event.tenant_id == tenant.pk
    assert event.actor_id == owner_user.pk
    assert event.action == AuditAction.CREATE
    assert event.target_type == "reporting.snapshot"
    assert event.target_id == "2026-01-15"
    assert event.metadata["reporting_event"] == "reporting.snapshot_created"
    assert event.metadata["rows"] == 3


def test_record_snapshot_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_snapshot(
        snapshot=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.snapshot_created",
        metadata={"snapshot_date": "2026-01-15", "rows": 5},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_SNAPSHOT
    assert event.target_id == "2026-01-15"
    assert event.action == AuditAction.CREATE
    assert event.metadata["rows"] == 5


def test_record_aggregate_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_aggregate(
        aggregate=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.aggregate_created",
        metadata={"rows": 10},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_AGGREGATE
    assert event.action == AuditAction.CREATE


def test_record_activity_feed_entry_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_activity_feed_entry(
        entry=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.activity_feed_entry_created",
        metadata={"source": "accounts"},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_ACTIVITY_FEED
    assert event.action == AuditAction.CREATE


def test_record_export_job_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_export_job(
        export_job=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.export_job_completed",
        metadata={"row_count": 10},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_EXPORT_JOB
    assert event.action == AuditAction.EXPORT


def test_record_saved_report_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_saved_report(
        saved_report=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.saved_report_created",
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_SAVED_REPORT
    assert event.action == AuditAction.CREATE


def test_record_report_run_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_report_run(
        report_run=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.report_run_recorded",
        metadata={"duration_ms": 42},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_REPORT_RUN
    assert event.action == AuditAction.CREATE


def test_record_report_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_report(
        report_key="accounts.users.summary",
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.accounts_viewed",
        metadata={"duration_ms": 42, "row_count": 5},
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_REPORT
    assert event.target_id == "accounts.users.summary"
    assert event.metadata["report_key"] == "accounts.users.summary"
    assert event.metadata["duration_ms"] == 42


def test_record_settings_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_settings(
        settings=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.settings_updated",
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_SETTINGS
    assert event.action == AuditAction.UPDATE


def test_record_quota_delegates(db, tenant, owner_user):
    event = ReportingAudit.record_quota(
        quota=None,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.quota_updated",
    )
    assert event.pk is not None
    assert event.target_type == ReportingAudit.TARGET_QUOTA
    assert event.action == AuditAction.UPDATE


def test_record_security_creates_event(db, tenant, owner_user):
    event = ReportingAudit.record_security(
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.security_event",
        metadata={"reason": "suspicious_access"},
    )
    assert event.pk is not None
    assert event.tenant_id == tenant.pk
    assert event.metadata["reporting_event"] == "reporting.security_event"


def test_record_report_with_explicit_target_id(db, tenant, owner_user):
    event = ReportingAudit.record_report(
        report_key="accounts.users.summary",
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.accounts_viewed",
        target_id="custom-id-999",
    )
    assert event.target_id == "custom-id-999"


def test_record_report_without_tenant_uses_current(db, tenant, owner_user):
    event = ReportingAudit.record_report(
        report_key="accounts.users.summary",
        actor=owner_user,
        tenant=None,
        event_code="reporting.accounts_viewed",
    )
    assert event.pk is not None
    assert event.tenant_id is None or event.tenant_id == tenant.pk


def test_audit_metadata_includes_reporting_event_key(db, tenant, owner_user):
    event = ReportingAudit.record(
        event_code="reporting.custom_event",
        actor=owner_user,
        tenant=tenant,
        target_type="reporting.report",
        target_id="some.key",
    )
    assert "reporting_event" in event.metadata
    assert event.metadata["reporting_event"] == "reporting.custom_event"


def test_record_snapshot_with_serialized_snapshot(db, tenant, owner_user):
    from apps.reporting.tests.factories import DailyStockSnapshotFactory
    snapshot = DailyStockSnapshotFactory(tenant=tenant)
    event = ReportingAudit.record_snapshot(
        snapshot=snapshot,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.snapshot_updated",
    )
    assert event.pk is not None
    assert event.target_id == str(snapshot.pk)
    assert event.action == AuditAction.UPDATE
    assert event.after is not None


def test_record_export_job_with_serialized_job(db, tenant, owner_user):
    from apps.reporting.tests.factories import ReportExportJobFactory
    job = ReportExportJobFactory(tenant=tenant, requested_by=owner_user)
    event = ReportingAudit.record_export_job(
        export_job=job,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.export_job_created",
    )
    assert event.target_id == str(job.pk)
    assert event.action == AuditAction.CREATE


def test_record_saved_report_with_serialized_report(db, tenant, owner_user):
    from apps.reporting.tests.factories import SavedReportDefinitionFactory
    saved = SavedReportDefinitionFactory(tenant=tenant, owner=owner_user)
    event = ReportingAudit.record_saved_report(
        saved_report=saved,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.saved_report_created",
    )
    assert event.target_id == str(saved.pk)
    assert event.action == AuditAction.CREATE


def test_record_report_run_with_serialized_run(db, tenant, owner_user):
    from apps.reporting.tests.factories import ReportRunFactory
    run = ReportRunFactory(tenant=tenant, actor=owner_user)
    event = ReportingAudit.record_report_run(
        report_run=run,
        actor=owner_user,
        tenant=tenant,
        event_code="reporting.report_run_recorded",
    )
    assert event.target_id == str(run.pk)
    assert event.action == AuditAction.CREATE


def test_audit_event_filter_by_target_type(db, tenant, owner_user):
    ReportingAudit.record_snapshot(
        snapshot=None, actor=owner_user, tenant=tenant,
        event_code="reporting.snapshot_created",
    )
    ReportingAudit.record_report(
        report_key="accounts.users.summary", actor=owner_user, tenant=tenant,
        event_code="reporting.accounts_viewed",
    )
    snapshot_events = AuditEvent.objects.filter(tenant=tenant, target_type=ReportingAudit.TARGET_SNAPSHOT)
    report_events = AuditEvent.objects.filter(tenant=tenant, target_type=ReportingAudit.TARGET_REPORT)
    assert snapshot_events.count() == 1
    assert report_events.count() == 1


def test_audit_event_metadata_reporting_event_key_pattern(db, tenant, owner_user):
    ReportingAudit.record_export_job(
        export_job=None, actor=owner_user, tenant=tenant,
        event_code="reporting.export_job_completed",
    )
    event = AuditEvent.objects.filter(tenant=tenant, target_type=ReportingAudit.TARGET_EXPORT_JOB).first()
    assert event.metadata["reporting_event"].startswith("reporting.")