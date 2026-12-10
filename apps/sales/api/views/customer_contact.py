# apps/sales/api/views/customer_contact.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.filters.customer_contact import CustomerContactFilter
from apps.sales.api.pagination import SalesPagination
from apps.sales.api.permissions.customer import CanEditCustomers, CanViewCustomers
from apps.sales.api.serializers.customer_contact import (
    CustomerContactCreateSerializer,
    CustomerContactDetailSerializer,
    CustomerContactListSerializer,
    CustomerContactUpdateSerializer,
)
from apps.sales.api.throttles import SalesReadThrottle, SalesWriteThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.exceptions import CustomerContactNotFound
from apps.sales.models import CustomerContact
from apps.sales.selectors.customer import CustomerSelector
from apps.sales.services.customer.customer_contact import CustomerContactService

__all__ = ["CustomerContactViewSet"]


class CustomerContactViewSet(SalesBaseViewSet):
    queryset = CustomerContact.objects.none()
    serializer_class = CustomerContactDetailSerializer
    pagination_class = SalesPagination
    filterset_class = CustomerContactFilter

    def get_permissions(self):
        if self.action in {"list", "retrieve"}:
            return [CanViewCustomers()]
        return [CanEditCustomers()]

    def get_throttles(self):
        if self.action in {"list", "retrieve"}:
            return [SalesReadThrottle()]
        return [SalesWriteThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    def list(self, request, *args, **kwargs):
        customer_id = request.query_params.get("customer_id")
        if not customer_id:
            return Response({"detail": "customer_id query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)
        customer = CustomerSelector.get_customer(actor=self._actor(), customer_id=customer_id)
        qs = customer.contacts.active() if hasattr(customer.contacts, "active") else customer.contacts.all()
        page = self.paginate_queryset(qs)
        serializer = CustomerContactListSerializer(page if page is not None else qs, many=True, context={"request": request})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        contact = CustomerContact.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if contact is None:
            raise CustomerContactNotFound("Customer contact not found.")
        return Response(CustomerContactDetailSerializer(contact, context={"request": request}).data)

    def create(self, request):
        serializer = CustomerContactCreateSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        contact = serializer.save()
        return Response(CustomerContactDetailSerializer(contact, context={"request": request}).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        contact = CustomerContact.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if contact is None:
            raise CustomerContactNotFound("Customer contact not found.")
        serializer = CustomerContactUpdateSerializer(contact, data=request.data, context={"request": request}, partial=True)
        serializer.is_valid(raise_exception=True)
        contact = serializer.save()
        return Response(CustomerContactDetailSerializer(contact, context={"request": request}).data)

    def destroy(self, request, pk=None):
        contact = CustomerContact.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if contact is None:
            raise CustomerContactNotFound("Customer contact not found.")
        CustomerContactService.delete_contact(actor=self._actor(), contact=contact, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="primary")
    def set_primary(self, request, pk=None):
        contact = CustomerContact.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if contact is None:
            raise CustomerContactNotFound("Customer contact not found.")
        contact = CustomerContactService.set_primary_contact(actor=self._actor(), contact=contact, request=request)
        return Response(CustomerContactDetailSerializer(contact, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        contact = CustomerContact.objects.for_tenant(self._actor().tenant_id).active().filter(pk=pk).first()
        if contact is None:
            raise CustomerContactNotFound("Customer contact not found.")
        contact = CustomerContactService.deactivate_contact(actor=self._actor(), contact=contact, request=request)
        return Response(CustomerContactDetailSerializer(contact, context={"request": request}).data)