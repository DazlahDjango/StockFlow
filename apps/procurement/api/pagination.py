from rest_framework.pagination import CursorPagination, PageNumberPagination


class ProcurementPageNumberPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_param = "page"


class ProcurementCursorPagination(CursorPagination):
    page_size = 25
    max_page_size = 100
    ordering = "-created_at"
    cursor_query_param = "cursor"