from rest_framework import viewsets


class SalesBaseViewSet(viewsets.GenericViewSet):
    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        return super().dispatch(request, *args, **kwargs)
