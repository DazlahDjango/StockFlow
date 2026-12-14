# apps/reporting/validators.py
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.reporting.constants import (
    ACTIVITY_FEED_MAX_LIMIT,
    EXPORT_JOB_MAX_RETENTION_DAYS,
    EXPORT_JOB_MAX_ROWS,
    REPORT_CACHE_MAX_TTL_SECONDS,
    REPORT_KEY_MAX_LENGTH,
    REPORT_NAME_MAX_LENGTH,
    REPORT_PERIOD_MAX_DAYS,
    REPORT_PERIOD_MIN_DAYS,
    SAVED_REPORT_DESCRIPTION_MAX_LENGTH,
    SAVED_REPORT_NAME_MAX_LENGTH,
)


def validate_report_key(value):
    if not value or not str(value).strip():
        raise ValidationError("Report key cannot be empty.")
    if len(value) > REPORT_KEY_MAX_LENGTH:
        raise ValidationError(f"Report key cannot exceed {REPORT_KEY_MAX_LENGTH} characters.")
    if " " in value:
        raise ValidationError("Report key cannot contain spaces.")


def validate_report_name(value):
    if not value or not str(value).strip():
        raise ValidationError("Report name cannot be empty.")
    if len(value) > REPORT_NAME_MAX_LENGTH:
        raise ValidationError(f"Report name cannot exceed {REPORT_NAME_MAX_LENGTH} characters.")


def validate_report_description(value):
    if value is not None and len(value) > SAVED_REPORT_DESCRIPTION_MAX_LENGTH:
        raise ValidationError(f"Description cannot exceed {SAVED_REPORT_DESCRIPTION_MAX_LENGTH} characters.")


def validate_saved_report_name(value):
    if not value or not str(value).strip():
        raise ValidationError("Saved report name cannot be empty.")
    if len(value) > SAVED_REPORT_NAME_MAX_LENGTH:
        raise ValidationError(f"Saved report name cannot exceed {SAVED_REPORT_NAME_MAX_LENGTH} characters.")


def validate_date_range(start_date, end_date):
    if start_date is None or end_date is None:
        raise ValidationError("Both start_date and end_date are required.")
    if start_date > end_date:
        raise ValidationError("start_date cannot be later than end_date.")
    days = (end_date - start_date).days + 1
    if days < REPORT_PERIOD_MIN_DAYS:
        raise ValidationError(f"Date range must be at least {REPORT_PERIOD_MIN_DAYS} day(s).")
    if days > REPORT_PERIOD_MAX_DAYS:
        raise ValidationError(f"Date range cannot exceed {REPORT_PERIOD_MAX_DAYS} days.")


def validate_not_future_date(value):
    if value is None:
        raise ValidationError("Date is required.")
    today = timezone.localdate()
    if value > today:
        raise ValidationError("Date cannot be in the future.")


def validate_timezone(value):
    if not value or not str(value).strip():
        raise ValidationError("Timezone cannot be empty.")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(value)
    except Exception:
        raise ValidationError("Invalid timezone.")


def validate_export_format(value):
    from apps.reporting.constants import EXPORT_FORMAT_CHOICES
    valid = {choice[0] for choice in EXPORT_FORMAT_CHOICES}
    if value not in valid:
        raise ValidationError("Unsupported export format.")


def validate_export_retention_days(value):
    if value is None:
        raise ValidationError("Retention days is required.")
    if value < 1:
        raise ValidationError("Retention days must be at least 1.")
    if value > EXPORT_JOB_MAX_RETENTION_DAYS:
        raise ValidationError(f"Retention days cannot exceed {EXPORT_JOB_MAX_RETENTION_DAYS}.")


def validate_export_row_count(value):
    if value is None:
        raise ValidationError("Row count is required.")
    if value < 0:
        raise ValidationError("Row count cannot be negative.")
    if value > EXPORT_JOB_MAX_ROWS:
        raise ValidationError(f"Row count cannot exceed {EXPORT_JOB_MAX_ROWS}.")


def validate_activity_limit(value):
    if value is None:
        raise ValidationError("Limit is required.")
    if value < 1:
        raise ValidationError("Limit must be at least 1.")
    if value > ACTIVITY_FEED_MAX_LIMIT:
        raise ValidationError(f"Limit cannot exceed {ACTIVITY_FEED_MAX_LIMIT}.")


def validate_cache_ttl(value):
    if value is None:
        raise ValidationError("Cache TTL is required.")
    if value < 0:
        raise ValidationError("Cache TTL cannot be negative.")
    if value > REPORT_CACHE_MAX_TTL_SECONDS:
        raise ValidationError(f"Cache TTL cannot exceed {REPORT_CACHE_MAX_TTL_SECONDS} seconds.")


def validate_warehouse_scope(warehouse_ids, tenant):
    if warehouse_ids is None:
        return
    if tenant is None:
        raise ValidationError("Tenant is required to validate warehouse scope.")
    from apps.warehouse.models.warehouse import Warehouse
    if not warehouse_ids:
        return
    valid_ids = set(
        Warehouse.objects.filter(tenant=tenant, id__in=list(warehouse_ids)).values_list("id", flat=True)
    )
    invalid = set(warehouse_ids) - valid_ids
    if invalid:
        raise ValidationError("One or more warehouses are invalid for this tenant.")


def validate_scope_date_window(start_date, end_date, tz_name=None):
    validate_date_range(start_date, end_date)
    if tz_name:
        validate_timezone(tz_name)
    today = timezone.localdate()
    if end_date > today + timedelta(days=1):
        raise ValidationError("end_date cannot be in the future.")


def validate_snapshot_date(value):
    if value is None:
        raise ValidationError("Snapshot date is required.")
    today = timezone.localdate()
    if value > today:
        raise ValidationError("Snapshot date cannot be in the future.")


def validate_snapshot_quantity(value):
    if value is None:
        raise ValidationError("Quantity is required.")
    if value < 0:
        raise ValidationError("Quantity cannot be negative.")


def validate_snapshot_value(value):
    if value is None:
        return
    if value < 0:
        raise ValidationError("Value cannot be negative.")


def validate_aggregate_period(value):
    from apps.reporting.constants import AGGREGATE_PERIOD_CHOICES
    valid = {choice[0] for choice in AGGREGATE_PERIOD_CHOICES}
    if value not in valid:
        raise ValidationError("Unsupported aggregate period.")


def validate_snapshot_granularity(value):
    from apps.reporting.constants import SNAPSHOT_GRANULARITY_CHOICES
    valid = {choice[0] for choice in SNAPSHOT_GRANULARITY_CHOICES}
    if value not in valid:
        raise ValidationError("Unsupported snapshot granularity.")


def validate_activity_source(value):
    from apps.reporting.constants import ACTIVITY_SOURCE_CHOICES
    valid = {choice[0] for choice in ACTIVITY_SOURCE_CHOICES}
    if value not in valid:
        raise ValidationError("Unsupported activity source.")


def validate_saved_report_visibility(value):
    from apps.reporting.constants import SAVED_REPORT_VISIBILITY_CHOICES
    valid = {choice[0] for choice in SAVED_REPORT_VISIBILITY_CHOICES}
    if value not in valid:
        raise ValidationError("Unsupported visibility.")