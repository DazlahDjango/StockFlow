from rest_framework.views import APIView

__all__ = ["ReportingAPIView"]


class ReportingAPIView(APIView):
    def dispatch(self, request, *args, **kwargs):
        kwargs.pop("tenant_slug", None)
        return super().dispatch(request, *args, **kwargs)
