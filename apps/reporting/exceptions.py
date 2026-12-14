# apps/reporting/exceptions.py
from apps.common.exceptions import (
    BusinessRuleViolation,
    ConflictError,
    DomainError,
    InvalidStateTransition,
    PermissionDeniedError,
    ResourceNotFound,
)

__all__ = [
    "ReportingDomainError",
    "ReportingPermissionDenied",
    "ReportingScopeDenied",
    "ReportingTenantRequired",
    "ReportingScopeInvalid",
    "ReportingTenantMismatch",
    "ReportingWarehouseScopeDenied",
    "ReportingNotFoundError",
    "ReportingReportNotFound",
    "ReportingProviderNotFound",
    "ReportingProviderInvalid",
    "ReportingSnapshotNotFound",
    "ReportingAggregateNotFound",
    "ReportingActivityFeedEntryNotFound",
    "ReportingExportJobNotFound",
    "ReportingSavedReportNotFound",
    "ReportingReportRunNotFound",
    "ReportingConflictError",
    "ReportingSnapshotConflict",
    "ReportingAggregateConflict",
    "ReportingExportJobConflict",
    "ReportingSavedReportConflict",
    "ReportingDuplicateReportKey",
    "ReportingDuplicateIdempotencyKey",
    "ReportingStateTransitionError",
    "ReportingExportStateTransitionError",
    "ReportingSnapshotStateError",
    "ReportingExportNotReady",
    "ReportingExportExpired",
    "ReportingExportEmpty",
    "ReportingExportTooLarge",
    "ReportingExportFormatInvalid",
    "ReportingSnapshotReconciliationError",
    "ReportingSnapshotUnreconciled",
    "ReportingActivityFeedError",
    "ReportingPolicyNotRegistered",
    "ReportingResourceNotRegistered",
    "ReportingProviderExecutionError",
    "ReportingQueryError",
    "ReportingSerializationError",
    "ReportingRateLimitExceeded",
]


class ReportingDomainError(DomainError):
    code = "reporting_domain_error"
    default_message = "Reporting domain error."


class ReportingPermissionDenied(ReportingDomainError, PermissionDeniedError):
    code = "reporting_permission_denied"
    default_message = "You do not have permission to perform this reporting action."


class ReportingScopeDenied(ReportingPermissionDenied):
    code = "reporting_scope_denied"
    default_message = "Report scope does not authorize this request."


class ReportingTenantRequired(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_tenant_required"
    default_message = "A tenant context is required for reporting."


class ReportingScopeInvalid(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_scope_invalid"
    default_message = "Report scope is invalid."


class ReportingTenantMismatch(ReportingScopeDenied):
    code = "reporting_tenant_mismatch"
    default_message = "Report scope tenant does not match the actor tenant."


class ReportingWarehouseScopeDenied(ReportingScopeDenied):
    code = "reporting_warehouse_scope_denied"
    default_message = "Report scope requests warehouses outside the actor assignment."


class ReportingNotFoundError(ReportingDomainError, ResourceNotFound):
    code = "reporting_not_found"
    default_message = "Reporting resource not found."


class ReportingReportNotFound(ReportingNotFoundError):
    code = "reporting_report_not_found"
    default_message = "Report definition not found."


class ReportingProviderNotFound(ReportingNotFoundError):
    code = "reporting_provider_not_found"
    default_message = "Report provider not found."


class ReportingProviderInvalid(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_provider_invalid"
    default_message = "Report provider configuration is invalid."


class ReportingSnapshotNotFound(ReportingNotFoundError):
    code = "reporting_snapshot_not_found"
    default_message = "Snapshot record not found."


class ReportingAggregateNotFound(ReportingNotFoundError):
    code = "reporting_aggregate_not_found"
    default_message = "Aggregate record not found."


class ReportingActivityFeedEntryNotFound(ReportingNotFoundError):
    code = "reporting_activity_feed_entry_not_found"
    default_message = "Activity feed entry not found."


class ReportingExportJobNotFound(ReportingNotFoundError):
    code = "reporting_export_job_not_found"
    default_message = "Export job not found."


class ReportingSavedReportNotFound(ReportingNotFoundError):
    code = "reporting_saved_report_not_found"
    default_message = "Saved report not found."


class ReportingReportRunNotFound(ReportingNotFoundError):
    code = "reporting_report_run_not_found"
    default_message = "Report run not found."


class ReportingConflictError(ReportingDomainError, ConflictError):
    code = "reporting_conflict"
    default_message = "Reporting resource conflicts with an existing record."


class ReportingSnapshotConflict(ReportingConflictError):
    code = "reporting_snapshot_conflict"
    default_message = "A snapshot already exists for this scope and date."


class ReportingAggregateConflict(ReportingConflictError):
    code = "reporting_aggregate_conflict"
    default_message = "An aggregate already exists for this scope and period."


class ReportingExportJobConflict(ReportingConflictError):
    code = "reporting_export_job_conflict"
    default_message = "Export job conflicts with an existing record."


class ReportingSavedReportConflict(ReportingConflictError):
    code = "reporting_saved_report_conflict"
    default_message = "Saved report conflicts with an existing record."


class ReportingDuplicateReportKey(ReportingConflictError):
    code = "reporting_duplicate_report_key"
    default_message = "A report definition with this key is already registered."


class ReportingDuplicateIdempotencyKey(ReportingConflictError):
    code = "reporting_duplicate_idempotency_key"
    default_message = "An export job with this idempotency key already exists."


class ReportingStateTransitionError(ReportingDomainError, InvalidStateTransition):
    code = "reporting_state_transition_invalid"
    default_message = "Invalid reporting state transition."


class ReportingExportStateTransitionError(ReportingStateTransitionError):
    code = "reporting_export_state_transition_invalid"
    default_message = "Invalid export job state transition."


class ReportingSnapshotStateError(ReportingStateTransitionError):
    code = "reporting_snapshot_state_invalid"
    default_message = "Snapshot is not in a valid state for this operation."


class ReportingExportNotReady(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_export_not_ready"
    default_message = "Export job has not completed yet."


class ReportingExportExpired(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_export_expired"
    default_message = "Export file has expired and is no longer available."


class ReportingExportEmpty(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_export_empty"
    default_message = "Export would contain no rows."


class ReportingExportTooLarge(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_export_too_large"
    default_message = "Export exceeds the maximum allowed row count."


class ReportingExportFormatInvalid(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_export_format_invalid"
    default_message = "Unsupported export format."


class ReportingSnapshotReconciliationError(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_snapshot_reconciliation_error"
    default_message = "Snapshot reconciliation failed."


class ReportingSnapshotUnreconciled(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_snapshot_unreconciled"
    default_message = "Snapshot has not been reconciled."


class ReportingActivityFeedError(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_activity_feed_error"
    default_message = "Activity feed operation failed."


class ReportingPolicyNotRegistered(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_policy_not_registered"
    default_message = "Reporting policy code is not registered."


class ReportingResourceNotRegistered(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_resource_not_registered"
    default_message = "Reporting resource type is not registered."


class ReportingProviderExecutionError(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_provider_execution_error"
    default_message = "Report provider execution failed."


class ReportingQueryError(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_query_error"
    default_message = "Report query failed."


class ReportingSerializationError(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_serialization_error"
    default_message = "Report serialization failed."


class ReportingRateLimitExceeded(ReportingDomainError, BusinessRuleViolation):
    code = "reporting_rate_limit_exceeded"
    default_message = "Reporting rate limit exceeded."