# apps/suppliers/api/views/supplier.py

from rest_framework import status
from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierFilter
from apps.suppliers.api.permissions import (
    CanCreateSupplier,
    CanDeleteSupplier,
    CanUpdateSupplier,
    CanViewSupplier,
    IsSupplierTenantMember,
)
from apps.suppliers.api.serializers import (
    SupplierBlockSerializer,
    SupplierBulkUpdateSerializer,
    SupplierCapabilitySerializer,
    SupplierCategoryLinkSerializer,
    SupplierCreateSerializer,
    SupplierDetailSerializer,
    SupplierListSerializer,
    SupplierLookupSerializer,
    SupplierMetadataSerializer,
    SupplierStatusUpdateSerializer,
    SupplierTagSerializer,
    SupplierUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.models import Supplier
from apps.suppliers.services.filters import SupplierFilterSet
from apps.suppliers.services.helpers import coerce_str
from apps.suppliers.services.lifecycle import (
    activate_supplier,
    archive_supplier,
    block_supplier,
    deactivate_supplier,
    restore_supplier,
    unblock_supplier,
)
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
    update_supplier_status,
)

__all__ = ["SupplierViewSet"]


class SupplierViewSet(SupplierBaseViewSet):
    queryset = Supplier.objects.none()
    permission_classes = (IsSupplierTenantMember,)
    filter_backends = (SupplierFilter,)
    filter_class = SupplierFilter
    lookup_url_kwarg = "supplier_id"
    ordering_fields = ("name", "code", "created_at", "updated_at", "status", "risk_level")
    ordering = ("name",)

    serializer_class_map = {
        "list": SupplierListSerializer,
        "retrieve": SupplierDetailSerializer,
        "create": SupplierCreateSerializer,
        "update": SupplierUpdateSerializer,
        "partial_update": SupplierUpdateSerializer,
        "search": SupplierListSerializer,
        "lookup": SupplierLookupSerializer,
        "bulk_update": SupplierBulkUpdateSerializer,
        "set_preferred": SupplierDetailSerializer,
        "unset_preferred": SupplierDetailSerializer,
        "add_capability": SupplierCapabilitySerializer,
        "remove_capability": SupplierCapabilitySerializer,
        "add_tag": SupplierTagSerializer,
        "remove_tag": SupplierTagSerializer,
        "set_metadata": SupplierMetadataSerializer,
        "link_categories": SupplierCategoryLinkSerializer,
        "unlink_categories": SupplierCategoryLinkSerializer,
        "change_status": SupplierStatusUpdateSerializer,
    }

    def get_permissions(self):
        if self.action in ("create", "bulk_update"):
            return (IsSupplierTenantMember(), CanCreateSupplier())
        if self.action in (
            "update",
            "partial_update",
            "set_preferred",
            "unset_preferred",
            "add_capability",
            "remove_capability",
            "add_tag",
            "remove_tag",
            "set_metadata",
            "link_categories",
            "unlink_categories",
            "activate",
            "deactivate",
            "block",
            "unblock",
            "archive",
            "restore",
            "change_status",
        ):
            return (IsSupplierTenantMember(), CanUpdateSupplier())
        if self.action in ("destroy", "soft_delete"):
            return (IsSupplierTenantMember(), CanDeleteSupplier())
        return (IsSupplierTenantMember(), CanViewSupplier())

    def _build_filter_set(self):
        query = self.request.query_params
        data = {k: query.get(k) for k in query.keys() if query.get(k) not in (None, "")}
        for multi in ("status", "type", "risk_level", "payment_term"):
            values = query.getlist(multi) if hasattr(query, "getlist") else []
            if values:
                data[multi] = values
        for multi in ("category_id", "tag", "capability"):
            values = query.getlist(multi) if hasattr(query, "getlist") else []
            if values:
                data[multi] = values
        filter_set = SupplierFilterSet(
            status=tuple(data.get("status") or ()),
            type=tuple(data.get("type") or ()),
            risk_level=tuple(data.get("risk_level") or ()),
            payment_term=tuple(data.get("payment_term") or ()),
            currency=(data.get("currency") or "").upper() or None,
            country=(data.get("country") or "").upper() or None,
            category_ids=tuple(data.get("category_id") or ()),
            tags=tuple(data.get("tag") or ()),
            capabilities=tuple(data.get("capability") or ()),
            is_preferred=_optional_bool(data.get("is_preferred")),
            is_blocked_for_procurement=_optional_bool(data.get("is_blocked_for_procurement")),
            is_deleted=_optional_bool(data.get("is_deleted")),
            search=data.get("search"),
            sort_field=data.get("sort_field") or "name",
            sort_direction=(data.get("sort_direction") or "asc").lower(),
            page=int(data.get("page") or 1),
            page_size=int(data.get("page_size") or 25),
        )
        return filter_set

    def list(self, request):
        filter_set = self._build_filter_set()
        page_obj = self.service_call(
            list_suppliers,
            filter_set=filter_set,
            page=filter_set.page,
            page_size=filter_set.page_size,
        )
        return self.paginated(page_obj, serializer_class=SupplierListSerializer)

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

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, supplier_id=None):
        supplier = self.service_call(activate_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, supplier_id=None):
        supplier = self.service_call(deactivate_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="block")
    def block(self, request, supplier_id=None):
        serializer = SupplierBlockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            block_supplier,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            reason=serializer.validated_data.get("reason") or "",
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="unblock")
    def unblock(self, request, supplier_id=None):
        supplier = self.service_call(unblock_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, supplier_id=None):
        supplier = self.service_call(archive_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, supplier_id=None):
        supplier = self.service_call(restore_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="status")
    def change_status(self, request, supplier_id=None):
        serializer = SupplierStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            update_supplier_status,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            target_status=serializer.validated_data["status"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="preferred/set")
    def set_preferred(self, request, supplier_id=None):
        supplier = self.service_call(set_preferred_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="preferred/unset")
    def unset_preferred(self, request, supplier_id=None):
        supplier = self.service_call(unset_preferred_supplier, supplier=self.service_call(get_supplier, supplier_id=supplier_id))
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="capabilities/add")
    def add_capability(self, request, supplier_id=None):
        serializer = SupplierCapabilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            add_supplier_capability,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            capability=serializer.validated_data["capability"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="capabilities/remove")
    def remove_capability(self, request, supplier_id=None):
        serializer = SupplierCapabilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            remove_supplier_capability,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            capability=serializer.validated_data["capability"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="tags/add")
    def add_tag(self, request, supplier_id=None):
        serializer = SupplierTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            add_supplier_tag,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            tag=serializer.validated_data["tag"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="tags/remove")
    def remove_tag(self, request, supplier_id=None):
        serializer = SupplierTagSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            remove_supplier_tag,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            tag=serializer.validated_data["tag"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="metadata")
    def set_metadata(self, request, supplier_id=None):
        serializer = SupplierMetadataSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            set_supplier_metadata,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            metadata_payload=serializer.validated_data["custom_fields"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="categories/link")
    def link_categories(self, request, supplier_id=None):
        serializer = SupplierCategoryLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            link_supplier_categories,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            category_ids=serializer.validated_data["category_ids"],
        )
        return self.success(SupplierDetailSerializer(supplier, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="categories/unlink")
    def unlink_categories(self, request, supplier_id=None):
        serializer = SupplierCategoryLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        supplier = self.service_call(
            unlink_supplier_categories,
            supplier=self.service_call(get_supplier, supplier_id=supplier_id),
            category_ids=serializer.validated_data["category_ids"],
        )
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
        return self.success(SupplierLookupSerializer(results, many=True, context=self.get_serializer_context()).data)


def _optional_bool(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "1", "yes", "y", "on"}:
        return True
    if text in {"false", "0", "no", "n", "off", ""}:
        return False
    return None