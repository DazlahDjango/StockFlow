# apps/suppliers/api/pagination.py

from rest_framework.pagination import CursorPagination, LimitOffsetPagination, PageNumberPagination
from rest_framework.response import Response

from apps.suppliers.constants import SUPPLIER_DEFAULT_PAGE_SIZE, SUPPLIER_MAX_PAGE_SIZE

__all__ = ["SupplierPageNumberPagination", "SupplierCursorPagination", "SupplierLimitOffsetPagination"]


class SupplierPageNumberPagination(PageNumberPagination):
    page_size = SUPPLIER_DEFAULT_PAGE_SIZE
    page_size_query_param = "page_size"
    max_page_size = SUPPLIER_MAX_PAGE_SIZE
    page_query_param = "page"
    invalid_page_message = "Invalid page."

    def get_paginated_response(self, data):
        return Response(
            {
                "count": self.page.paginator.count,
                "page": self.page.number,
                "page_size": self.page.paginator.per_page,
                "pages": self.page.paginator.num_pages,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )


class SupplierLimitOffsetPagination(LimitOffsetPagination):
    default_limit = SUPPLIER_DEFAULT_PAGE_SIZE
    limit_query_param = "limit"
    offset_query_param = "offset"
    max_limit = SUPPLIER_MAX_PAGE_SIZE

    def get_paginated_response(self, data):
        return Response(
            {
                "count": self.count,
                "limit": self.limit,
                "offset": self.offset,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )


class SupplierCursorPagination(CursorPagination):
    page_size = SUPPLIER_DEFAULT_PAGE_SIZE
    max_page_size = SUPPLIER_MAX_PAGE_SIZE
    page_size_query_param = "page_size"
    ordering = "-created_at"
    cursor_query_param = "cursor"

    def get_paginated_response(self, data):
        return Response(
            {
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )