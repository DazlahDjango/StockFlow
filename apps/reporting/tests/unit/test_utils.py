# apps/reporting/tests/unit/test_utils.py
import pytest
from datetime import date, datetime, timedelta

from apps.reporting.utils import (
    as_list,
    chunked,
    decimal_str,
    export_filename,
    first_or_none,
    parse_iso_date,
    row_count,
    safe_filename,
    scope_payload,
    to_date_bounds,
    to_datetime_bounds,
)

__all__ = []


def test_parse_iso_date_string():
    assert parse_iso_date("2026-01-15") == date(2026, 1, 15)


def test_parse_iso_date_date():
    d = date(2026, 1, 15)
    assert parse_iso_date(d) == d


def test_parse_iso_date_datetime():
    d = datetime(2026, 1, 15, 10, 30)
    assert parse_iso_date(d) == date(2026, 1, 15)


def test_parse_iso_date_invalid():
    assert parse_iso_date("not a date") is None
    assert parse_iso_date("") is None
    assert parse_iso_date(None) is None


def test_to_date_bounds_from_scope(scope):
    start, end = to_date_bounds(scope)
    assert start == scope.start_date
    assert end == scope.end_date


def test_to_date_bounds_default(tenant):
    from apps.reporting.access.report_scope import ReportScope
    scope = ReportScope(tenant=tenant, timezone_name="UTC")
    start, end = to_date_bounds(scope, days=7)
    assert (end - start).days == 6


def test_to_datetime_bounds(scope):
    start_dt, end_dt = to_datetime_bounds(scope)
    assert start_dt.date() == scope.start_date
    assert end_dt.date() == scope.end_date + timedelta(days=1)


def test_row_count_dict_with_rows():
    assert row_count({"rows": [1, 2, 3]}) == 3


def test_row_count_dict_with_items():
    assert row_count({"items": ["a", "b"]}) == 2


def test_row_count_dict_without_known_key():
    assert row_count({"foo": "bar"}) == 1


def test_row_count_list():
    assert row_count([1, 2, 3, 4]) == 4


def test_row_count_tuple():
    assert row_count((1, 2)) == 2


def test_row_count_none():
    assert row_count(None) == 0


def test_row_count_scalar():
    assert row_count("string") == 1
    assert row_count(42) == 1


def test_decimal_str_none():
    assert decimal_str(None) == "0"


def test_decimal_str_decimal():
    from decimal import Decimal
    assert decimal_str(Decimal("12.34")) == "12.34"


def test_decimal_str_int():
    assert decimal_str(42) == "42"


def test_decimal_str_string_number():
    assert decimal_str("12.34") == "12.34"


def test_safe_filename_strips_special_chars():
    assert safe_filename("my file!@#$.csv") == "my_file_.csv"


def test_safe_filename_fallback():
    assert safe_filename("") == "export"
    assert safe_filename("   ") == "export"
    assert safe_filename(None) == "export"


def test_safe_filename_max_length():
    long_name = "a" * 300
    result = safe_filename(long_name, max_length=10)
    assert len(result) == 10


def test_export_filename_format():
    result = export_filename("accounts.users.summary", "csv")
    assert result.startswith("report_accounts_users_summary_")
    assert result.endswith(".csv")


def test_export_filename_with_prefix():
    result = export_filename("sales.orders.list", "xlsx", prefix="acme")
    assert result.startswith("acme_sales_orders_list_")
    assert result.endswith(".xlsx")


def test_export_filename_with_timestamp():
    from datetime import datetime as dt
    ts = dt(2026, 1, 15, 10, 30, 0)
    result = export_filename("k", "pdf", timestamp=ts)
    assert "20260115_103000" in result


def test_chunked_batches():
    result = list(chunked([1, 2, 3, 4, 5], size=2))
    assert result == [[1, 2], [3, 4], [5]]


def test_chunked_empty():
    assert list(chunked([], size=5)) == []


def test_chunked_invalid_size():
    with pytest.raises(ValueError):
        list(chunked([1], size=0))
    with pytest.raises(ValueError):
        list(chunked([1], size=-1))


def test_first_or_none_list():
    assert first_or_none([1, 2, 3]) == 1


def test_first_or_none_empty():
    assert first_or_none([]) is None


def test_first_or_none_none():
    assert first_or_none(None) is None


def test_as_list_list():
    assert as_list([1, 2]) == [1, 2]


def test_as_list_tuple():
    assert as_list((1, 2)) == [1, 2]


def test_as_list_set():
    result = as_list({1, 2})
    assert sorted(result) == [1, 2]


def test_as_list_none():
    assert as_list(None) == []


def test_as_list_scalar():
    assert as_list("hello") == ["hello"]


def test_scope_payload_none():
    assert scope_payload(None) is None


def test_scope_payload(scope):
    payload = scope_payload(scope)
    assert payload["tenant_id"] == scope.tenant_id
    assert payload["timezone"] == scope.timezone_name