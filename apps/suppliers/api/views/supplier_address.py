# apps/suppliers/api/views/supplier_address.py

from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierAddressFilter
from apps.suppliers.api.permissions import CanUpdateSupplier, CanViewSupplier, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierAddressCreateSerializer,
    SupplierAddressDetailSerializer,
    SupplierAddressListSerializer,
    SupplierAddressUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierNestedViewSet
from apps.suppliers.models import SupplierAddress
from apps.suppliers.services.address import (
    create_address,
    delete_address,
    get_address,
    list_addresses,
    restore_address,
    set_default_address,
    unset_default_address,
    update_address,
)

__all__ = ["SupplierAddressViewSet"]


class SupplierAddressViewSet(SupplierNestedViewSet):
    queryset = SupplierAddress.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSupplier)
    filter_backends = (SupplierAddressFilter,)
    filter_class = SupplierAddressFilter
    lookup_url_kwarg = "address_id"

    serializer_class_map = {
        "list": SupplierAddressListSerializer,
        "retrieve": SupplierAddressDetailSerializer,
        "create": SupplierAddressCreateSerializer,
        "update": SupplierAddressUpdateSerializer,
        "partial_update": SupplierAddressUpdateSerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "restore", "unset_default"):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action == "set_default":
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        addresses = self.service_call(list_addresses, supplier=supplier)
        page = int(request.query_params.get("page", 1) or 1)
        page_size = int(request.query_params.get("page_size", 25) or 25)
        return self.paginated_list(addresses, serializer_class=SupplierAddressListSerializer, page=page, page_size=page_size)
        
    def retrieve(self, request, supplier_id=None, address_id=None):
        address = self.service_call(get_address, address_id=address_id)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    def create(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        serializer = SupplierAddressCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        address = self.service_call(create_address, supplier=supplier, payload=serializer.validated_data)
        return self.created(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None, address_id=None):
        address = self.service_call(get_address, address_id=address_id)
        serializer = SupplierAddressUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        address = self.service_call(update_address, address=address, payload=serializer.validated_data)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None, address_id=None):
        address = self.service_call(get_address, address_id=address_id)
        serializer = SupplierAddressUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        address = self.service_call(update_address, address=address, payload=serializer.validated_data)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None, address_id=None):
        address = self.service_call(get_address, address_id=address_id)
        self.service_call(delete_address, address=address)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None, address_id=None):
        address = self.service_call(get_address, address_id=address_id, include_deleted=True)
        address = self.service_call(restore_address, address=address)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="default/set")
    def set_default(self, request, supplier_id=None, address_id=None):
        supplier = self.get_parent_supplier()
        address = self.service_call(get_address, address_id=address_id)
        address = self.service_call(set_default_address, supplier=supplier, address=address)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="default/unset")
    def unset_default(self, request, supplier_id=None, address_id=None):
        supplier = self.get_parent_supplier()
        address = self.service_call(get_address, address_id=address_id)
        address = self.service_call(unset_default_address, supplier=supplier, address=address)
        return self.success(SupplierAddressDetailSerializer(address, context=self.get_serializer_context()).data)