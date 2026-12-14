# apps/reporting/api/pagination.py
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from apps.reporting.constants import ACTIVITY_FEED_DEFAULT_LIMIT, ACTIVITY_FEED_MAX_LIMIT
from apps.reporting.utils import row_count

__all__ = ["ReportPagination", "ReportListPagination", "ActivityFeedPagination"]


class ReportPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 500

    def get_paginated_response(self, data):
        return Response({
            "count": self.page.paginator.count,
            "page": self.page.number,
            "page_size": self.get_page_size(self.request),
            "pages": self.page.paginator.num_pages,
            "has_next": self.page.has_next(),
            "has_previous": self.page.has_previous(),
            "results": data,
        })

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "properties": {
                "count": {"type": "integer"},
                "page": {"type": "integer"},
                "page_size": {"type": "integer"},
                "pages": {"type": "integer"},
                "has_next": {"type": "boolean"},
                "has_previous": {"type": "boolean"},
                "results": schema,
            },
        }


class ReportListPagination(ReportPagination):
    page_size = 25
    max_page_size = 250


class ActivityFeedPagination(ReportPagination):
    page_size = ACTIVITY_FEED_DEFAULT_LIMIT
    max_page_size = ACTIVITY_FEED_MAX_LIMIT