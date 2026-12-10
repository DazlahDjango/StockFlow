# apps/sales/api/views/sales_policy.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.sales_policy import SalesPolicyFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.policy import CanEditPolicies, CanViewPolicies
from apps.sales.api.serializers.sales_policy import (
    SalesPolicyDetailSerializer,
    SalesPolicyListSerializer,
    SalesPolicyUpdateSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.exceptions import SalesPolicyNotFound
from apps.sales.models import SalesPolicy

__all__ = ["SalesPolicyViewSet"]


class SalesPolicyViewSet(SalesBaseViewSet):
    queryset = SalesPolicy.objects.none()
    serializer_class = SalesPolicyDetailSerializer
    pagination_class = SalesPagination
    filterset_class = SalesPolicyFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewPolicies()]
        return [CanEditPolicies()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = SalesPolicy.objects.for_tenant(self._actor().tenant_id).ordered_by_key()
        page = self.paginate_queryset(qs)
        serializer = SalesPolicyListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        policy = SalesPolicy.objects.for_tenant(self._actor().tenant_id).filter(pk=pk).first()
        if policy is None:
            raise SalesPolicyNotFound("Sales policy not found.")
        return Response(SalesPolicyDetailSerializer(policy, context={"request": request}).data)

    def partial_update(self, request, pk=None):
        policy = SalesPolicy.objects.for_tenant(self._actor().tenant_id).filter(pk=pk).first()
        if policy is None:
            raise SalesPolicyNotFound("Sales policy not found.")
        serializer = SalesPolicyUpdateSerializer(policy, data={"key": policy.key, **request.data}, context={"request": request}, partial=True)
        serializer.is_valid(raise_exception=True)
        policy = serializer.save()
        return Response(SalesPolicyDetailSerializer(policy, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path="snapshot")
    def snapshot(self, request):
        return Response(getattr(self._actor(), "sales_policy_snapshot", {}))