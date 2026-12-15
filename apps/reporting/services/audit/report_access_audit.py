# apps/reporting/services/audit/reporting_audit.py
from apps.common.constants import AuditAction
from apps.common.services.audit import record_audit, record_security_event

__all__ = ["ReportingAudit", "REPORTING_AUDIT_TARGET_PREFIX"]

REPORTING_AUDIT_TARGET_PREFIX = "reporting"

_FALLBACK_ACTIONS = {
    "reporting.dashboard_viewed": AuditAction.UPDATE,
    "reporting.dashboard_exported": AuditAction.EXPORT,
    "reporting.kpi_viewed": AuditAction.UPDATE,
    "reporting.inventory_overview_viewed": AuditAction.UPDATE,
    "reporting.stock_by_location_viewed": AuditAction.UPDATE,
    "reporting.stock_by_category_viewed": AuditAction.UPDATE,
    "reporting.low_stock_viewed": AuditAction.UPDATE,
    "reporting.top_moving_viewed": AuditAction.UPDATE,
    "reporting.purchase_order_summary_viewed": AuditAction.UPDATE,
    "reporting.stock_summary_viewed": AuditAction.UPDATE,
    "reporting.recent_activity_viewed": AuditAction.UPDATE,
    "reporting.movement_history_viewed": AuditAction.UPDATE,
    "reporting.sales_summary_viewed": AuditAction.UPDATE,
    "reporting.supplier_summary_viewed": AuditAction.UPDATE,
    "reporting.warehouse_utilization_viewed": AuditAction.UPDATE,
    "reporting.snapshot_created": AuditAction.CREATE,
    "reporting.snapshot_updated": AuditAction.UPDATE,
    "reporting.snapshot_rebuilt": AuditAction.UPDATE,
    "reporting.snapshot_reconciled": AuditAction.POST,
    "reporting.snapshot_reconciliation_failed": AuditAction.POST,
    "reporting.snapshot_pruned": AuditAction.SOFT_DELETE,
    "reporting.snapshot_deleted": AuditAction.SOFT_DELETE,
    "reporting.aggregate_created": AuditAction.CREATE,
    "reporting.aggregate_updated": AuditAction.UPDATE,
    "reporting.aggregate_rebuilt": AuditAction.UPDATE,
    "reporting.aggregate_deleted": AuditAction.SOFT_DELETE,
    "reporting.activity_feed_entry_created": AuditAction.CREATE,
    "reporting.activity_feed_entry_read": AuditAction.UPDATE,
    "reporting.activity_feed_entry_marked_read": AuditAction.UPDATE,
    "reporting.activity_feed_rebuilt": AuditAction.UPDATE,
    "reporting.activity_feed_pruned": AuditAction.SOFT_DELETE,
    "reporting.activity_feed_deleted": AuditAction.SOFT_DELETE,
    "reporting.export_job_created": AuditAction.CREATE,
    "reporting.export_job_started": AuditAction.UPDATE,
    "reporting.export_job_completed": AuditAction.EXPORT,
    "reporting.export_job_failed": AuditAction.UPDATE,
    "reporting.export_job_cancelled": AuditAction.CANCEL,
    "reporting.export_job_downloaded": AuditAction.EXPORT,
    "reporting.export_job_deleted": AuditAction.SOFT_DELETE,
    "reporting.export_job_expired": AuditAction.SOFT_DELETE,
    "reporting.saved_report_created": AuditAction.CREATE,
    "reporting.saved_report_updated": AuditAction.UPDATE,
    "reporting.saved_report_deleted": AuditAction.SOFT_DELETE,
    "reporting.saved_report_restored": AuditAction.RESTORE,
    "reporting.saved_report_shared": AuditAction.UPDATE,
    "reporting.saved_report_unshared": AuditAction.UPDATE,
    "reporting.saved_report_run": AuditAction.UPDATE,
    "reporting.report_run_recorded": AuditAction.CREATE,
    "reporting.report_run_failed": AuditAction.UPDATE,
    "reporting.settings_updated": AuditAction.UPDATE,
    "reporting.quota_updated": AuditAction.UPDATE,
    "reporting.admin_configured": AuditAction.UPDATE,
}


class ReportingAudit:
    TARGET_SNAPSHOT = f"{REPORTING_AUDIT_TARGET_PREFIX}.snapshot"
    TARGET_AGGREGATE = f"{REPORTING_AUDIT_TARGET_PREFIX}.aggregate"
    TARGET_ACTIVITY_FEED = f"{REPORTING_AUDIT_TARGET_PREFIX}.activity_feed"
    TARGET_EXPORT_JOB = f"{REPORTING_AUDIT_TARGET_PREFIX}.export_job"
    TARGET_SAVED_REPORT = f"{REPORTING_AUDIT_TARGET_PREFIX}.saved_report"
    TARGET_REPORT_RUN = f"{REPORTING_AUDIT_TARGET_PREFIX}.report_run"
    TARGET_REPORT = f"{REPORTING_AUDIT_TARGET_PREFIX}.report"
    TARGET_SETTINGS = f"{REPORTING_AUDIT_TARGET_PREFIX}.settings"
    TARGET_QUOTA = f"{REPORTING_AUDIT_TARGET_PREFIX}.quota"

    @staticmethod
    def _resolve_action(event_code):
        return _FALLBACK_ACTIONS.get(event_code, AuditAction.UPDATE)

    @staticmethod
    def _base_metadata(event_code, metadata):
        payload = {"reporting_event": event_code}
        if metadata:
            payload.update(metadata)
        return payload

    @staticmethod
    def _target_id(instance, metadata, event_code):
        target_id = getattr(instance, "pk", None)
        if target_id is None:
            target_id = (metadata or {}).get("target_id") or (metadata or {}).get("snapshot_date")
        return str(target_id or event_code)

    @classmethod
    def record(cls, *, event_code, actor=None, tenant=None, target_type=None, target_id=None, before=None, after=None, metadata=None, request=None):
        return record_audit(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target_type=target_type,
            target_id=target_id,
            before=before,
            after=after,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )

    @classmethod
    def record_report(cls, *, report_key, actor=None, tenant=None, event_code, target_id=None, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant,
            target_type=cls.TARGET_REPORT,
            target_id=str(target_id) if target_id is not None else str(report_key),
            before=before,
            after=None,
            metadata={"report_key": report_key, **(metadata or {})},
            request=request,
        )

    @classmethod
    def record_snapshot(cls, *, snapshot, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(snapshot, "tenant", None),
            target_type=cls.TARGET_SNAPSHOT,
            target_id=cls._target_id(snapshot, metadata, event_code),
            before=before,
            after=snapshot,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_aggregate(cls, *, aggregate, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(aggregate, "tenant", None),
            target_type=cls.TARGET_AGGREGATE,
            target_id=cls._target_id(aggregate, metadata, event_code),
            before=before,
            after=aggregate,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_activity_feed_entry(cls, *, entry, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(entry, "tenant", None),
            target_type=cls.TARGET_ACTIVITY_FEED,
            target_id=cls._target_id(entry, metadata, event_code),
            before=before,
            after=entry,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_export_job(cls, *, export_job, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(export_job, "tenant", None),
            target_type=cls.TARGET_EXPORT_JOB,
            target_id=cls._target_id(export_job, metadata, event_code),
            before=before,
            after=export_job,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_saved_report(cls, *, saved_report, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(saved_report, "tenant", None),
            target_type=cls.TARGET_SAVED_REPORT,
            target_id=cls._target_id(saved_report, metadata, event_code),
            before=before,
            after=saved_report,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_report_run(cls, *, report_run, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(report_run, "tenant", None),
            target_type=cls.TARGET_REPORT_RUN,
            target_id=cls._target_id(report_run, metadata, event_code),
            before=before,
            after=report_run,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_settings(cls, *, settings, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(settings, "tenant", None),
            target_type=cls.TARGET_SETTINGS,
            target_id=cls._target_id(settings, metadata, event_code),
            before=before,
            after=settings,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_quota(cls, *, quota, actor=None, tenant=None, event_code, before=None, metadata=None, request=None):
        return cls.record(
            event_code=event_code,
            actor=actor,
            tenant=tenant or getattr(quota, "tenant", None),
            target_type=cls.TARGET_QUOTA,
            target_id=cls._target_id(quota, metadata, event_code),
            before=before,
            after=quota,
            metadata=metadata,
            request=request,
        )

    @classmethod
    def record_security(cls, *, actor=None, tenant=None, event_code="reporting.security_event", target=None, metadata=None, request=None):
        return record_security_event(
            action=cls._resolve_action(event_code),
            actor=actor,
            tenant=tenant,
            target=target,
            metadata=cls._base_metadata(event_code, metadata),
            request=request,
        )