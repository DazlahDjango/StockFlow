# apps/sales/api/views/return_reason.py

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers
from rest_framework.response import Response

from apps.sales.api.permissions.return_order import CanViewReturns
from apps.sales.api.throttles import SalesReadThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import SalesPolicy
from apps.sales.services import ReturnReasonService

__all__ = ["ReturnReasonViewSet"]


class ReturnReasonEntrySerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()


class ReturnReasonResponseSerializer(serializers.Serializer):
    reasons = ReturnReasonEntrySerializer(many=True)
    dispositions = ReturnReasonEntrySerializer(many=True)


@extend_schema_view(
    list=extend_schema(responses={200: ReturnReasonResponseSerializer}),
)
class ReturnReasonViewSet(SalesBaseViewSet):
    serializer_class = ReturnReasonResponseSerializer
    queryset = SalesPolicy.objects.none()

    def get_permissions(self):
        return [CanViewReturns()]

    def get_throttles(self):
        return [SalesReadThrottle()]

    def list(self, request):
        return Response({
            "reasons": ReturnReasonService.list_reasons(),
            "dispositions": ReturnReasonService.list_dispositions(),
        })