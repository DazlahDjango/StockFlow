from __future__ import annotations

from collections import OrderedDict
from typing import Any

from rest_framework.pagination import CursorPagination, LimitOffsetPagination, PageNumberPagination
from rest_framework.response import Response


class ConfigsPageNumberPagination(PageNumberPagination):
    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 500
    page_query_param = "page"

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.page.paginator.count), ("page", self.page.number), ("page_size", self.get_page_size(self.request)), ("total_pages", self.page.paginator.num_pages), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))

    def get_paginated_response_schema(self, schema: dict[str, Any]) -> dict[str, Any]:
        return {"type": "object", "properties": {"count": {"type": "integer"}, "page": {"type": "integer"}, "page_size": {"type": "integer"}, "total_pages": {"type": "integer"}, "next": {"type": "string", "nullable": True}, "previous": {"type": "string", "nullable": True}, "results": schema}}


class ConfigsLimitOffsetPagination(LimitOffsetPagination):
    default_limit = 50
    max_limit = 500
    limit_query_param = "limit"
    offset_query_param = "offset"

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.count), ("limit", self.limit), ("offset", self.offset), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))


class ConfigsCursorPagination(CursorPagination):
    page_size = 50
    max_page_size = 500
    page_size_query_param = "page_size"
    ordering = "-created_at"

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("next", self.get_next_link()), ("previous", self.get_previous_link()), ("page_size", self.page_size), ("results", data)]))


class ConfigsAuditPagination(CursorPagination):
    page_size = 100
    max_page_size = 500
    page_size_query_param = "page_size"
    ordering = "-sequence"

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("next", self.get_next_link()), ("previous", self.get_previous_link()), ("page_size", self.page_size), ("results", data)]))


class ConfigsJobPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.page.paginator.count), ("page", self.page.number), ("page_size", self.get_page_size(self.request)), ("total_pages", self.page.paginator.num_pages), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))


class ConfigsBackupPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.page.paginator.count), ("page", self.page.number), ("page_size", self.get_page_size(self.request)), ("total_pages", self.page.paginator.num_pages), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))


class ConfigsRestorePagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.page.paginator.count), ("page", self.page.number), ("page_size", self.get_page_size(self.request)), ("total_pages", self.page.paginator.num_pages), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))


class ConfigsRiskPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 200

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("count", self.page.paginator.count), ("page", self.page.number), ("page_size", self.get_page_size(self.request)), ("total_pages", self.page.paginator.num_pages), ("next", self.get_next_link()), ("previous", self.get_previous_link()), ("results", data)]))


class ConfigsHealthPagination(CursorPagination):
    page_size = 50
    max_page_size = 200
    page_size_query_param = "page_size"
    ordering = "-checked_at"

    def get_paginated_response(self, data: Any) -> Response:
        return Response(OrderedDict([("next", self.get_next_link()), ("previous", self.get_previous_link()), ("page_size", self.page_size), ("results", data)]))