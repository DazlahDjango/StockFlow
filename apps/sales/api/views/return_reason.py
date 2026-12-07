# apps/sales/api/views/return_reason.py

from rest_framework import viewsets
from rest_framework.response import Response

from apps.sales.api.permissions.return_order import CanViewReturns
from apps.sales.api.throttles import SalesReadThrottle
from apps.sales.constants import ReturnDisposition, ReturnReason

__all__ = ["ReturnReasonViewSet"]


class ReturnReasonViewSet(viewsets.GenericViewSet):
    def get_permissions(self):
        return [CanViewReturns()]

    def get_throttles(self):
        return [SalesReadThrottle()]

    def list(self, request):
        return Response({
            "reasons": [{"value": v, "label": l} for v, l in ReturnReason.choices],
            "dispositions": [{"value": v, "label": l} for v, l in ReturnDisposition.choices],
        })