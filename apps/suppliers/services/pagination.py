# apps/suppliers/services/pagination.py

from dataclasses import dataclass
from typing import Any, Iterable

from apps.suppliers.constants import SUPPLIER_DEFAULT_PAGE_SIZE, SUPPLIER_MAX_PAGE_SIZE
from apps.suppliers.services.helpers import paginate_queryset

__all__ = ["SupplierPaginator", "build_page_payload"]


@dataclass(frozen=True)
class SupplierPaginator:
    page: int = 1
    page_size: int = SUPPLIER_DEFAULT_PAGE_SIZE
    max_page_size: int = SUPPLIER_MAX_PAGE_SIZE

    def normalize(self):
        size = self.page_size if self.page_size and self.page_size > 0 else SUPPLIER_DEFAULT_PAGE_SIZE
        return SupplierPaginator(page=self.page or 1, page_size=min(size, self.max_page_size), max_page_size=self.max_page_size)

    def paginate(self, queryset):
        normalized = self.normalize()
        return paginate_queryset(queryset, page=normalized.page, page_size=normalized.page_size)


def build_page_payload(page_obj) -> dict:
    if page_obj is None:
        return {"results": [], "count": 0, "page": 1, "page_size": SUPPLIER_DEFAULT_PAGE_SIZE, "pages": 0}
    return {
        "results": list(page_obj.object_list),
        "count": page_obj.paginator.count,
        "page": page_obj.number,
        "page_size": page_obj.paginator.per_page,
        "pages": page_obj.paginator.num_pages,
    }