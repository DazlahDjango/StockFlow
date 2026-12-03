from apps.common.api.pagination import DefaultPageNumberPagination

__all__ = ["WarehousePagination"]


class WarehousePagination(DefaultPageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 200