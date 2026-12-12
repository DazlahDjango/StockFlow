# apps/suppliers/api/views/supplier_contact.py

from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierContactFilter
from apps.suppliers.api.permissions import CanSetPrimaryContact, CanUpdateSupplier, CanViewSupplier, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierContactCreateSerializer,
    SupplierContactDetailSerializer,
    SupplierContactListSerializer,
    SupplierContactUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierNestedViewSet
from apps.suppliers.models import SupplierContact
from apps.suppliers.services.contact import (
    create_contact,
    delete_contact,
    get_contact,
    list_contacts,
    restore_contact,
    set_primary_contact,
    unset_primary_contact,
    update_contact,
)

__all__ = ["SupplierContactViewSet"]


class SupplierContactViewSet(SupplierNestedViewSet):
    queryset = SupplierContact.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSupplier)
    filter_backends = (SupplierContactFilter,)
    filter_class = SupplierContactFilter
    lookup_url_kwarg = "contact_id"

    serializer_class_map = {
        "list": SupplierContactListSerializer,
        "retrieve": SupplierContactDetailSerializer,
        "create": SupplierContactCreateSerializer,
        "update": SupplierContactUpdateSerializer,
        "partial_update": SupplierContactUpdateSerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "restore", "unset_primary"):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action == "set_primary":
            return (IsSupplierTenantMember(), CanSetPrimaryContact())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        contacts = self.service_call(list_contacts, supplier=supplier)
        page = int(request.query_params.get("page", 1) or 1)
        page_size = int(request.query_params.get("page_size", 25) or 25)
        return self.paginated_list(contacts, serializer_class=SupplierContactListSerializer, page=page, page_size=page_size)

    def retrieve(self, request, supplier_id=None, contact_id=None):
        contact = self.service_call(get_contact, contact_id=contact_id)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    def create(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        serializer = SupplierContactCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        contact = self.service_call(create_contact, supplier=supplier, payload=serializer.validated_data)
        return self.created(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None, contact_id=None):
        contact = self.service_call(get_contact, contact_id=contact_id)
        serializer = SupplierContactUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        contact = self.service_call(update_contact, contact=contact, payload=serializer.validated_data)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None, contact_id=None):
        contact = self.service_call(get_contact, contact_id=contact_id)
        serializer = SupplierContactUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        contact = self.service_call(update_contact, contact=contact, payload=serializer.validated_data)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None, contact_id=None):
        contact = self.service_call(get_contact, contact_id=contact_id)
        self.service_call(delete_contact, contact=contact)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None, contact_id=None):
        contact = self.service_call(get_contact, contact_id=contact_id, include_deleted=True)
        contact = self.service_call(restore_contact, contact=contact)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="primary/set")
    def set_primary(self, request, supplier_id=None, contact_id=None):
        supplier = self.get_parent_supplier()
        contact = self.service_call(get_contact, contact_id=contact_id)
        contact = self.service_call(set_primary_contact, supplier=supplier, contact=contact)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="primary/unset")
    def unset_primary(self, request, supplier_id=None, contact_id=None):
        supplier = self.get_parent_supplier()
        contact = self.service_call(get_contact, contact_id=contact_id)
        contact = self.service_call(unset_primary_contact, supplier=supplier, contact=contact)
        return self.success(SupplierContactDetailSerializer(contact, context=self.get_serializer_context()).data)