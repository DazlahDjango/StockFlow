# apps/reporting/tests/unit/test_pagination.py
from apps.reporting.api.pagination import (
    ActivityFeedPagination,
    ReportListPagination,
    ReportPagination,
)

__all__ = []


def test_report_pagination_defaults():
    assert ReportPagination.page_size == 50
    assert ReportPagination.max_page_size == 500
    assert ReportPagination.page_size_query_param == "page_size"


def test_report_list_pagination_defaults():
    assert ReportListPagination.page_size == 25
    assert ReportListPagination.max_page_size == 250


def test_activity_feed_pagination_defaults():
    from apps.reporting.constants import ACTIVITY_FEED_DEFAULT_LIMIT, ACTIVITY_FEED_MAX_LIMIT
    assert ActivityFeedPagination.page_size == ACTIVITY_FEED_DEFAULT_LIMIT
    assert ActivityFeedPagination.max_page_size == ACTIVITY_FEED_MAX_LIMIT