# apps/reporting/tests/unit/test_validators.py
import pytest
from datetime import date, timedelta

from django.core.exceptions import ValidationError

from apps.reporting.constants import REPORT_PERIOD_MAX_DAYS
from apps.reporting.validators import (
    validate_activity_limit,
    validate_activity_source,
    validate_aggregate_period,
    validate_cache_ttl,
    validate_date_range,
    validate_export_format,
    validate_export_retention_days,
    validate_export_row_count,
    validate_not_future_date,
    validate_report_description,
    validate_report_key,
    validate_report_name,
    validate_saved_report_name,
    validate_saved_report_visibility,
    validate_snapshot_date,
    validate_snapshot_granularity,
    validate_snapshot_quantity,
    validate_snapshot_value,
    validate_timezone,
)

__all__ = []


def test_validate_report_key_ok():
    validate_report_key("accounts.users.summary")


def test_validate_report_key_empty():
    with pytest.raises(ValidationError):
        validate_report_key("")
    with pytest.raises(ValidationError):
        validate_report_key("   ")


def test_validate_report_key_with_space():
    with pytest.raises(ValidationError):
        validate_report_key("accounts users summary")


def test_validate_report_key_too_long():
    with pytest.raises(ValidationError):
        validate_report_key("a" * 200)


def test_validate_report_name_ok():
    validate_report_name("Users summary")


def test_validate_report_name_empty():
    with pytest.raises(ValidationError):
        validate_report_name("")


def test_validate_report_description_ok():
    validate_report_description("A short description")


def test_validate_report_description_too_long():
    with pytest.raises(ValidationError):
        validate_report_description("a" * 600)


def test_validate_saved_report_name_ok():
    validate_saved_report_name("My saved report")


def test_validate_saved_report_name_empty():
    with pytest.raises(ValidationError):
        validate_saved_report_name("")


def test_validate_date_range_ok():
    validate_date_range(date(2026, 1, 1), date(2026, 1, 31))


def test_validate_date_range_reversed():
    with pytest.raises(ValidationError):
        validate_date_range(date(2026, 1, 31), date(2026, 1, 1))


def test_validate_date_range_too_long():
    with pytest.raises(ValidationError):
        validate_date_range(
            date(2020, 1, 1),
            date(2020, 1, 1) + timedelta(days=REPORT_PERIOD_MAX_DAYS),
        )


def test_validate_date_range_none():
    with pytest.raises(ValidationError):
        validate_date_range(None, date(2026, 1, 1))
    with pytest.raises(ValidationError):
        validate_date_range(date(2026, 1, 1), None)


def test_validate_timezone_ok():
    validate_timezone("UTC")
    validate_timezone("Africa/Nairobi")


def test_validate_timezone_invalid():
    with pytest.raises(ValidationError):
        validate_timezone("Not/A/Zone")


def test_validate_timezone_empty():
    with pytest.raises(ValidationError):
        validate_timezone("")


def test_validate_export_format_ok():
    validate_export_format("csv")
    validate_export_format("xlsx")
    validate_export_format("pdf")


def test_validate_export_format_invalid():
    with pytest.raises(ValidationError):
        validate_export_format("docx")


def test_validate_export_retention_days_ok():
    validate_export_retention_days(7)


def test_validate_export_retention_days_invalid():
    with pytest.raises(ValidationError):
        validate_export_retention_days(0)
    with pytest.raises(ValidationError):
        validate_export_retention_days(1000)


def test_validate_export_row_count_ok():
    validate_export_row_count(0)
    validate_export_row_count(1000)


def test_validate_export_row_count_invalid():
    with pytest.raises(ValidationError):
        validate_export_row_count(-1)


def test_validate_activity_limit_ok():
    validate_activity_limit(50)


def test_validate_activity_limit_invalid():
    with pytest.raises(ValidationError):
        validate_activity_limit(0)
    with pytest.raises(ValidationError):
        validate_activity_limit(10000)


def test_validate_cache_ttl_ok():
    validate_cache_ttl(60)


def test_validate_cache_ttl_invalid():
    with pytest.raises(ValidationError):
        validate_cache_ttl(-1)
    with pytest.raises(ValidationError):
        validate_cache_ttl(99999)


def test_validate_snapshot_date_ok():
    validate_snapshot_date(date(2026, 1, 1))


def test_validate_snapshot_date_future():
    from datetime import timedelta
    from django.utils import timezone
    with pytest.raises(ValidationError):
        validate_snapshot_date(timezone.localdate() + timedelta(days=1))


def test_validate_snapshot_quantity_ok():
    validate_snapshot_quantity(0)
    validate_snapshot_quantity(100)


def test_validate_snapshot_quantity_negative():
    with pytest.raises(ValidationError):
        validate_snapshot_quantity(-1)


def test_validate_snapshot_value_ok():
    validate_snapshot_value(None)
    validate_snapshot_value(0)
    validate_snapshot_value(100)


def test_validate_snapshot_value_negative():
    with pytest.raises(ValidationError):
        validate_snapshot_value(-1)


def test_validate_snapshot_granularity_ok():
    validate_snapshot_granularity("daily")


def test_validate_snapshot_granularity_invalid():
    with pytest.raises(ValidationError):
        validate_snapshot_granularity("hourly")


def test_validate_aggregate_period_ok():
    validate_aggregate_period("day")


def test_validate_aggregate_period_invalid():
    with pytest.raises(ValidationError):
        validate_aggregate_period("fortnight")


def test_validate_activity_source_ok():
    validate_activity_source("accounts")


def test_validate_activity_source_invalid():
    with pytest.raises(ValidationError):
        validate_activity_source("unknown")


def test_validate_saved_report_visibility_ok():
    validate_saved_report_visibility("private")


def test_validate_saved_report_visibility_invalid():
    with pytest.raises(ValidationError):
        validate_saved_report_visibility("public")