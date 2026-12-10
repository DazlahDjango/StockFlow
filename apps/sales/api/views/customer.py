# apps/sales/api/views/customer.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.customer import CustomerFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.customer import (
    CanBlacklistCustomers,
    CanCreateCustomers,
    CanDeleteCustomers,
    CanEditCustomers,
    CanExportCustomers,
    CanViewCustomers,
)
from apps.sales.api.serializers.customer import (
    CustomerBlacklistSerializer,
    CustomerCreateSerializer,
    CustomerDetailSerializer,
    CustomerListSerializer,
    CustomerStatusChangeSerializer,
    CustomerUpdateSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesSensitiveThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.models import Customer
from apps.sales.selectors.customer import CustomerSelector
from apps.sales.services.customer.customer_management import CustomerManagementService

__all__ = ["CustomerViewSet"]


class CustomerViewSet(SalesBaseViewSet):
    queryset = Customer.objects.none()
    serializer_class = CustomerDetailSerializer
    pagination_class = SalesPagination
    filterset_class = CustomerFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewCustomers()]
        if self.action == "create":
            return [CanCreateCustomers()]
        if self.action in {"update", "partial_update", "status", "unblacklist"}:
            return [CanEditCustomers()]
        if self.action == "destroy":
            return [CanDeleteCustomers()]
        if self.action == "blacklist":
            return [CanBlacklistCustomers()]
        if self.action == "export":
            return [CanExportCustomers()]
        return [CanViewCustomers()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        if self.action == "export":
            return [SalesSensitiveThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        qs = CustomerSelector.list_customers(actor=self._actor(), filters=request.query_params.dict())
        page = self.paginate_queryset(qs)
        serializer = CustomerListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    def create(self, request):
        serializer = CustomerCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        customer = serializer.save()
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def update(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        serializer = CustomerUpdateSerializer(customer, data=request.data, context={"request": request}, partial=False)
        serializer.is_valid(raise_exception=True)
        customer = serializer.save()
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    def partial_update(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        serializer = CustomerUpdateSerializer(customer, data=request.data, context={"request": request}, partial=True)
        serializer.is_valid(raise_exception=True)
        customer = serializer.save()
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    def destroy(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        CustomerManagementService.soft_delete_customer(actor=self._actor(), customer=customer, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="blacklist")
    def blacklist(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        serializer = CustomerBlacklistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerManagementService.blacklist_customer(actor=self._actor(), customer=customer, reason=serializer.validated_data["reason"], request=request)
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="unblacklist")
    def unblacklist(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        customer = CustomerManagementService.unblacklist_customer(actor=self._actor(), customer=customer, request=request)
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="status")
    def status(self, request, pk=None):
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=pk)
        serializer = CustomerStatusChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        customer = CustomerManagementService.change_status(actor=self._actor(), customer=customer, target_status=serializer.validated_data["status"], reason=serializer.validated_data.get("reason", ""), request=request)
        return Response(CustomerDetailSerializer(customer, context={"request": request}).data)

    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request):
        qs = CustomerSelector.list_customers(actor=self._actor(), filters=request.query_params.dict())
        data = CustomerListSerializer(qs, many=True, context={"request": request}).data
        return Response({"count": len(data), "rows": data})