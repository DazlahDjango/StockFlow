# apps/suppliers/api/views/supplier.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.suppliers.api.filters import SupplierFilter
from apps.suppliers.api.permissions import (
    CanCreateSupplier,
    CanDeleteSupplier,
    CanUpdateSupplier,
    CanViewSupplier,
    IsSupplierTenantMember,
)
from apps.suppliers.api.serializers import (
    SupplierBulkUpdateSerializer,
    SupplierCapabilitySerializer,
    SupplierCategoryLinkSerializer,
    SupplierCreateSerializer,
    SupplierDetailSerializer,
    SupplierListSerializer,
    SupplierMetadataSerializer,
    SupplierTagSerializer,
    SupplierUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.services.helpers import coerce_str
from apps.suppliers.services.supplier import (
    add_supplier_capability,
    add_supplier_tag,
    bulk_update_suppliers,
    create_supplier,
    delete_supplier,
    get_supplier,
    link_supplier_categories,
    list_suppliers,
    lookup_suppliers,
    remove_supplier_capability,
    remove_supplier_tag,
    search_suppliers,
    set_preferred_supplier,
    set_supplier_metadata,
    soft_delete_supplier,
    unlink_supplier_categories,
    unset_preferred_supplier,
    update_supplier,
)

__all__ = ["SupplierViewSet"]


class SupplierViewSet(SupplierBaseViewSet):
    permission_classes = (IsSupplierTenantMember,)
    filter_backends = (SupplierFilter,)
    filter_class = SupplierFilter
    lookup_url_kwarg = "supplier_id"
    ordering_fields = ("name", "code", "created_at", "updated_at", "status", "risk_level")
    ordering = ("name",)

    def get_permissions(self):
        if self.action in ("create", "bulk_update"):
            return (IsSupplierTenantMember(), CanCreateSupplier())
        if self.action in ("update", "partial_update"):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action in ("destroy", "soft_delete"):
            return (IsSupplierTenantMember(), CanDeleteSupplier())
        if self.action in (
            "set_preferred",
            "unset_preferred",
            "add_capability",
            "remove_capability",
            "add_tag",
            "remove_tag",
            "set_metadata",
            "link_categories",
            "unlink_categories",
        ):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def list(self, request):
        filter_set = SupplierFilter(request.query_params, queryset=None).form.cleaned_data if False else None
        page = self.service_call(
            list_suppliers,
            filter_set=None,
            page=int(request.query_params.get("page", 1) or 1),
            page_size=int(request.query_params.get("page_size", 25) or 25),
        )
        return self.paginated(page, serializer_class=SupplierListSerializer)

    def retrieve(self, request, supplier_id=None):
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    def create(self, request):
        serializer = SupplierCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(create_supplier, payload=serializer.validated_data)
        return self.created(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    def update(self, request, supplier_id=None):
        serializer = SupplierUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(update_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id), payload=serializer.validated_data)
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    def partial_update(self, request, supplier_id=None):
        serializer = SupplierUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(update_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id), payload=serializer.validated_data)
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    def destroy(self, request, supplier_id=None):
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        self.service_call(delete_supplier, supplier=supplier)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="soft-delete")
    def soft_delete(self, request, supplier_id=None):
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        self.service_call(soft_delete_supplier, supplier=supplier)
        return self.no_content()

    @action(detail=False, methods=["post"], url_path="bulk-update")
    def bulk_update(self, request):
        serializer = SupplierBulkUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        results = self.service_call(bulk_update_suppliers, updates=serializer.validated_data["updates"])
        return self.success([SupplierDetailSerializer(s, context=self.get_serializer_context()).data for s in results])

    @action(detail=True, methods=["post"], url_path="preferred/set")
    def set_preferred(self, request, supplier_id=None):
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(set_preferred_supplier, supplier=supplier)
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="preferred/unset")
    def unset_preferred(self, request, supplier_id=None):
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(unset_preferred_supplier, supplier=supplier)
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="capabilities/add")
    def add_capability(self, request, supplier_id=None):
        serializer = SupplierCapabilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(add_supplier_capability, supplier=supplier, capability=serializer.validated_data["capability"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="capabilities/remove")
    def remove_capability(self, request, supplier_id=None):
        serializer = SupplierCapabilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(remove_supplier_capability, supplier=supplier, capability=serializer.validated_data["capability"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="tags/add")
    def add_tag(self, request, supplier_id=None):
        serializer = SupplierTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(add_supplier_tag, supplier=supplier, tag=serializer.validated_data["tag"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="tags/remove")
    def remove_tag(self, request, supplier_id=None):
        serializer = SupplierTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(remove_supplier_tag, supplier=supplier, tag=serializer.validated_data["tag"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="metadata")
    def set_metadata(self, request, supplier_id=None):
        serializer = SupplierMetadataSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(set_supplier_metadata, supplier=supplier, metadata_payload=serializer.validated_data["custom_fields"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="categories/link")
    def link_categories(self, request, supplier_id=None):
        serializer = SupplierCategoryLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(link_supplier_categories, supplier=supplier, category_ids=serializer.validated_data["category_ids"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="categories/unlink")
    def unlink_categories(self, request, supplier_id=None):
        serializer = SupplierCategoryLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(get_supplier, supplier_id=supplier_id)
        supplier = self.service_call(unlink_supplier_categories, supplier=supplier, category_ids=serializer.validated_data["category_ids"])
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["get"], url_path="search")
    def search(self, request):
        term = coerce_str(request.query_params.get("q"))
        limit = int(request.query_params.get("limit", 25) or 25)
        results = self.service_call(search_suppliers, term=term, limit=limit)
        return self.success(SupplierListSerializer(results, many=True, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["get"], url_path="lookup")
    def lookup(self, request):
        term = coerce_str(request.query_params.get("q")) or None
        limit = int(request.query_params.get("limit", 25) or 25)
        results = self.service_call(lookup_suppliers, term=term, limit=limit)
        from apps.suppliers.api.serializers import SupplierLookupSerializer
        return self.success(SupplierLookupSerializer(results, many=True, context=self.get_serializer_context()).data)