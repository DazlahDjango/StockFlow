# apps/sales/api/views/base.py

from rest_framework import viewsets


class SalesBaseViewSet(viewsets.GenericViewSet):
    queryset = None
    serializer_class = None

    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        actor = getattr(self.request, "sales_actor", None)
        if actor is None or not getattr(actor, "tenant_id", None):
            if self.queryset is not None:
                return self.queryset.none()
            return None
        if self.queryset is None:
            return None
        return self.queryset.filter(tenant_id=actor.tenant_id)

    def get_serializer_class(self):
        if self.serializer_class is not None:
            return self.serializer_class
        # Fall back to the first non-None serializer_class hint subclasses can set
        for attr in ("list_serializer_class", "detail_serializer_class"):
            serializer = getattr(self, attr, None)
            if serializer is not None:
                return serializer
        return super().get_serializer_class()