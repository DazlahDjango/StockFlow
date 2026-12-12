# apps/suppliers/api/views/supplier_note.py

from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierNoteFilter
from apps.suppliers.api.permissions import (
    CanUpdateSupplier,
    CanViewSupplier,
    CanViewSupplierNotesRestricted,
    IsSupplierTenantMember,
)
from apps.suppliers.api.serializers import (
    SupplierNoteCreateSerializer,
    SupplierNoteDetailSerializer,
    SupplierNoteListSerializer,
    SupplierNoteUpdateSerializer,
    SupplierNoteVisibilitySerializer,
)
from apps.suppliers.api.views.base import SupplierNestedViewSet
from apps.suppliers.models import SupplierNote
from apps.suppliers.services.note import (
    change_note_visibility,
    create_note,
    delete_note,
    get_note,
    list_notes,
    pin_note,
    restore_note,
    unpin_note,
    update_note,
)

__all__ = ["SupplierNoteViewSet"]


class SupplierNoteViewSet(SupplierNestedViewSet):
    queryset = SupplierNote.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSupplier)
    filter_backends = (SupplierNoteFilter,)
    filter_class = SupplierNoteFilter
    lookup_url_kwarg = "note_id"

    serializer_class_map = {
        "list": SupplierNoteListSerializer,
        "retrieve": SupplierNoteDetailSerializer,
        "create": SupplierNoteCreateSerializer,
        "update": SupplierNoteUpdateSerializer,
        "partial_update": SupplierNoteUpdateSerializer,
        "visibility": SupplierNoteVisibilitySerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "restore", "pin", "unpin"):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action == "visibility":
            return (IsSupplierTenantMember(), CanViewSupplierNotesRestricted())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        notes = self.service_call(list_notes, supplier=supplier)
        page = int(request.query_params.get("page", 1) or 1)
        page_size = int(request.query_params.get("page_size", 25) or 25)
        return self.paginated_list(notes, serializer_class=SupplierNoteListSerializer, page=page, page_size=page_size)
        
    def retrieve(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    def create(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        serializer = SupplierNoteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        note = self.service_call(create_note, supplier=supplier, payload=serializer.validated_data)
        return self.created(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        serializer = SupplierNoteUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        note = self.service_call(update_note, note=note, payload=serializer.validated_data)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        serializer = SupplierNoteUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        note = self.service_call(update_note, note=note, payload=serializer.validated_data)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        self.service_call(delete_note, note=note)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id, include_deleted=True)
        note = self.service_call(restore_note, note=note)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="pin")
    def pin(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        note = self.service_call(pin_note, note=note)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="unpin")
    def unpin(self, request, supplier_id=None, note_id=None):
        note = self.service_call(get_note, note_id=note_id)
        note = self.service_call(unpin_note, note=note)
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="visibility")
    def visibility(self, request, supplier_id=None, note_id=None):
        serializer = SupplierNoteVisibilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        note = self.service_call(get_note, note_id=note_id)
        note = self.service_call(change_note_visibility, note=note, visibility=serializer.validated_data["visibility"])
        return self.success(SupplierNoteDetailSerializer(note, context=self.get_serializer_context()).data)