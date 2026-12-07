# apps/suppliers/api/views/base.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet, ViewSet

from apps.suppliers.api.pagination import SupplierPageNumberPagination
from apps.suppliers.services.context import get_context, require_context
from apps.suppliers.services.pagination import build_page_payload

__all__ = ["SupplierBaseViewSet", "SupplierNestedViewSet"]


class SupplierBaseViewSet(GenericViewSet):
    pagination_class = SupplierPageNumberPagination
    context_service = staticmethod(require_context)

    def get_service_context(self):
        request = self.request
        return self.context_service(request=request)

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

    def get_serializer_context(self):
        return {"request": self.request, "view": self, "format": self.format_kwarg, "tenant": getattr(self.request, "tenant", None)}


class SupplierNestedViewSet(SupplierBaseViewSet):
    parent_lookup_url_kwarg = "supplier_id"

    def get_parent(self):
        from apps.suppliers.services.supplier import get_supplier
        return self.service_call(get_supplier, supplier_id=self.kwargs.get(self.parent_lookup_url_kwarg))

    def get_parent_supplier(self):
        return self.get_parent()