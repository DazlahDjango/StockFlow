from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from apps.suppliers.api.pagination import SupplierPageNumberPagination
from apps.suppliers.services.pagination import build_page_payload
from apps.suppliers.services.permissions import assert_context
from apps.suppliers.services.context import require_context

__all__ = ["SupplierBaseViewSet", "SupplierNestedViewSet"]


class SupplierBaseViewSet(GenericViewSet):
    pagination_class = SupplierPageNumberPagination
    serializer_class_map = {}

    def get_serializer_class(self):
        if self.action in self.serializer_class_map:
            return self.serializer_class_map[self.action]
        if self.serializer_class_map:
            return list(self.serializer_class_map.values())[0]
        raise AssertionError(
            f"'{self.__class__.__name__}' should either include a `serializer_class` attribute, "
            f"or override the `get_serializer_class()` method."
        )

    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        if "supplier_supplier_id" in kwargs:
            kwargs["supplier_id"] = kwargs.pop("supplier_supplier_id")
        return super().dispatch(request, *args, **kwargs)

    def get_service_context(self):
        return require_context(request=self.request)

    def service_call(self, fn, *args, **kwargs):
        context = self.get_service_context()
        return fn(context=context, *args, **kwargs)

    def success(self, data=None, *, status_code=status.HTTP_200_OK):
        return Response(data if data is not None else {}, status=status_code)

    def created(self, data=None):
        return Response(data if data is not None else {}, status=status.HTTP_201_CREATED)

    def no_content(self):
        return Response(status=status.HTTP_204_NO_CONTENT)

    def paginated(self, page_obj, serializer_class=None, *, context=None, extra=None):
        payload = build_page_payload(page_obj)
        if serializer_class is not None:
            payload["results"] = serializer_class(payload["results"], many=True, context=context or self.get_serializer_context()).data
        if extra:
            payload.update(extra)
        return Response(payload)

    def paginated_list(self, data, *, serializer_class=None, page=1, page_size=25, extra=None):
        items = list(data)
        total = len(items)
        page = max(int(page or 1), 1)
        page_size = max(int(page_size or 25), 1)
        start = (page - 1) * page_size
        end = start + page_size
        slice_ = items[start:end]
        payload = {
            "count": total,
            "page": page,
            "page_size": page_size,
            "pages": (total + page_size - 1) // page_size if page_size else 0,
            "results": slice_,
        }
        if serializer_class is not None:
            payload["results"] = serializer_class(slice_, many=True, context=self.get_serializer_context()).data
        if extra:
            payload.update(extra)
        return Response(payload)

    def get_serializer_context(self):
        return {"request": self.request, "view": self, "format": self.format_kwarg, "tenant": getattr(self.request, "tenant", None)}


class SupplierNestedViewSet(SupplierBaseViewSet):
    parent_lookup_url_kwarg = "supplier_id"
    schema_path_integer_parameters = {"supplier_supplier_id"}

    def get_parent(self):
        from apps.suppliers.services.supplier import get_supplier
        supplier_id = self.kwargs.get(self.parent_lookup_url_kwarg) or self.kwargs.get("pk")
        return self.service_call(get_supplier, supplier_id=supplier_id)

    def get_parent_supplier(self):
        return self.get_parent()