from rest_framework.pagination import CursorPagination, PageNumberPagination

from apps.common.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE, MIN_PAGE_SIZE

__all__ = ["InventoryPageNumberPagination", "InventoryLargePagination", "InventoryMovementCursorPagination"]


class InventoryPageNumberPagination(PageNumberPagination):
    page_size = DEFAULT_PAGE_SIZE
    page_size_query_param = "page_size"
    max_page_size = MAX_PAGE_SIZE
    min_page_size = MIN_PAGE_SIZE

    def get_page_size(self, request):
        size = super().get_page_size(request)
        if size is None:
            return self.page_size
        if size < self.min_page_size:
            return self.min_page_size
        return size


class InventoryLargePagination(InventoryPageNumberPagination):
    page_size = MAX_PAGE_SIZE
    max_page_size = MAX_PAGE_SIZE


class InventoryMovementCursorPagination(CursorPagination):
    page_size = DEFAULT_PAGE_SIZE
    page_size_query_param = "page_size"
    max_page_size = MAX_PAGE_SIZE
    ordering = ("-occurred_at", "-id")