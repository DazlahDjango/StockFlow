# apps/suppliers/api/views/supplier_document.py

from rest_framework.decorators import action
from rest_framework.response import Response

from apps.suppliers.api.filters import SupplierDocumentFilter
from apps.suppliers.api.permissions import CanApproveSupplierDocument, CanUpdateSupplier, CanViewSupplier, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierDocumentCreateSerializer,
    SupplierDocumentDetailSerializer,
    SupplierDocumentListSerializer,
    SupplierDocumentRejectSerializer,
    SupplierDocumentReplaceSerializer,
    SupplierDocumentUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierNestedViewSet
from apps.suppliers.models import SupplierDocument
from apps.suppliers.services.document import (
    approve_document,
    build_document_download_url,
    delete_document,
    expire_document,
    get_document,
    list_documents,
    log_document_download,
    reject_document,
    replace_document,
    restore_document,
    upload_document,
    verify_document,
    update_document_metadata,
)

__all__ = ["SupplierDocumentViewSet"]


class SupplierDocumentViewSet(SupplierNestedViewSet):
    queryset = SupplierDocument.objects.none()
    permission_classes = (IsSupplierTenantMember, CanViewSupplier)
    filter_backends = (SupplierDocumentFilter,)
    filter_class = SupplierDocumentFilter
    lookup_url_kwarg = "document_id"

    serializer_class_map = {
        "list": SupplierDocumentListSerializer,
        "retrieve": SupplierDocumentDetailSerializer,
        "create": SupplierDocumentCreateSerializer,
        "update": SupplierDocumentUpdateSerializer,
        "partial_update": SupplierDocumentUpdateSerializer,
        "replace": SupplierDocumentReplaceSerializer,
        "reject": SupplierDocumentRejectSerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy", "restore", "replace"):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action in ("approve", "reject", "expire", "verify"):
            return (IsSupplierTenantMember(), CanApproveSupplierDocument())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        documents = self.service_call(list_documents, supplier=supplier)
        page = int(request.query_params.get("page", 1) or 1)
        page_size = int(request.query_params.get("page_size", 25) or 25)
        return self.paginated_list(documents, serializer_class=SupplierDocumentListSerializer, page=page, page_size=page_size)
        
    def retrieve(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    def create(self, request, supplier_id=None):
        supplier = self.get_parent_supplier()
        serializer = SupplierDocumentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        file_obj = data.pop("file")
        document = self.service_call(upload_document, supplier=supplier, file_obj=file_obj, payload=data)
        return self.created(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        serializer = SupplierDocumentUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        document = self.service_call(update_document_metadata, document=document, payload=serializer.validated_data)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        serializer = SupplierDocumentUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        document = self.service_call(update_document_metadata, document=document, payload=serializer.validated_data)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        self.service_call(delete_document, document=document)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="replace")
    def replace(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        serializer = SupplierDocumentReplaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = dict(serializer.validated_data)
        file_obj = data.pop("file")
        replacement = self.service_call(replace_document, document=document, file_obj=file_obj, payload=data)
        return self.success(SupplierDocumentDetailSerializer(replacement, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id, include_deleted=True)
        document = self.service_call(restore_document, document=document)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        document = self.service_call(approve_document, document=document)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="reject")
    def reject(self, request, supplier_id=None, document_id=None):
        serializer = SupplierDocumentRejectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        document = self.service_call(get_document, document_id=document_id)
        document = self.service_call(reject_document, document=document, reason=serializer.validated_data["reason"])
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="expire")
    def expire(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        document = self.service_call(expire_document, document=document)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        document = self.service_call(verify_document, document=document)
        return self.success(SupplierDocumentDetailSerializer(document, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["get"], url_path="download")
    def download(self, request, supplier_id=None, document_id=None):
        document = self.service_call(get_document, document_id=document_id)
        url = self.service_call(build_document_download_url, document=document)
        self.service_call(log_document_download, document=document)
        return self.success({"url": url})