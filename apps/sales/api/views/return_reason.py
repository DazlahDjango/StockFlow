# apps/sales/api/views/return_reason.py

from apps.sales.api.views.base import SalesBaseViewSet
from rest_framework.response import Response

from apps.sales.api.permissions.return_order import CanViewReturns
from apps.sales.api.throttles import SalesReadThrottle
from apps.sales.services import ReturnReasonService

__all__ = ["ReturnReasonViewSet"]


class ReturnReasonViewSet(SalesBaseViewSet):
    def get_permissions(self):
        return [CanViewReturns()]

    def get_throttles(self):
        return [SalesReadThrottle()]

    def list(self, request):
        return Response({
            "reasons": ReturnReasonService.list_reasons(),
            "dispositions": ReturnReasonService.list_dispositions(),
        })