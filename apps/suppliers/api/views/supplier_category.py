# apps/suppliers/api/views/supplier_category.py

from rest_framework.decorators import action

from apps.suppliers.api.filters import SupplierCategoryFilter
from apps.suppliers.api.permissions import CanManageSupplierCategories, IsSupplierTenantMember
from apps.suppliers.api.serializers import (
    SupplierCategoryCreateSerializer,
    SupplierCategoryDetailSerializer,
    SupplierCategoryListSerializer,
    SupplierCategoryMoveSerializer,
    SupplierCategoryUpdateSerializer,
)
from apps.suppliers.api.views.base import SupplierBaseViewSet
from apps.suppliers.models import SupplierCategory
from apps.suppliers.services.category import (
    create_category,
    delete_category,
    get_category,
    get_category_tree,
    list_categories,
    move_category,
    restore_category,
    update_category,
)

__all__ = ["SupplierCategoryViewSet"]


class SupplierCategoryViewSet(SupplierBaseViewSet):
    queryset = SupplierCategory.objects.none()
    permission_classes = (IsSupplierTenantMember, CanManageSupplierCategories)
    filter_backends = (SupplierCategoryFilter,)
    filter_class = SupplierCategoryFilter
    lookup_url_kwarg = "category_id"

    serializer_class_map = {
        "list": SupplierCategoryListSerializer,
        "retrieve": SupplierCategoryDetailSerializer,
        "create": SupplierCategoryCreateSerializer,
        "update": SupplierCategoryUpdateSerializer,
        "partial_update": SupplierCategoryUpdateSerializer,
        "move": SupplierCategoryMoveSerializer,
        "tree": SupplierCategoryDetailSerializer,
    }

    def list(self, request):
        categories = self.service_call(list_categories)
        return self.success(SupplierCategoryListSerializer(categories, many=True, context=self.get_serializer_context()).data)

    def retrieve(self, request, category_id=None):
        category = self.service_call(get_category, category_id=category_id)
        return self.success(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    def create(self, request):
        serializer = SupplierCategoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = self.service_call(create_category, payload=serializer.validated_data)
        return self.created(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    def update(self, request, category_id=None):
        category = self.service_call(get_category, category_id=category_id)
        serializer = SupplierCategoryUpdateSerializer(data=request.data, partial=False)
        serializer.is_valid(raise_exception=True)
        category = self.service_call(update_category, category=category, payload=serializer.validated_data)
        return self.success(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    def partial_update(self, request, category_id=None):
        category = self.service_call(get_category, category_id=category_id)
        serializer = SupplierCategoryUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        category = self.service_call(update_category, category=category, payload=serializer.validated_data)
        return self.success(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    def destroy(self, request, category_id=None):
        category = self.service_call(get_category, category_id=category_id)
        self.service_call(delete_category, category=category)
        return self.no_content()

    @action(detail=True, methods=["post"], url_path="move")
    def move(self, request, category_id=None):
        serializer = SupplierCategoryMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = self.service_call(get_category, category_id=category_id)
        category = self.service_call(move_category, category=category, parent_id=serializer.validated_data.get("parent_id"))
        return self.success(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, category_id=None):
        category = self.service_call(get_category, category_id=category_id, include_deleted=True)
        category = self.service_call(restore_category, category=category)
        return self.success(SupplierCategoryDetailSerializer(category, context=self.get_serializer_context()).data)

    @action(detail=False, methods=["get"], url_path="tree")
    def tree(self, request):
        tree = self.service_call(get_category_tree)
        def serialize_node(node):
            return {
                "category": SupplierCategoryDetailSerializer(node["category"], context=self.get_serializer_context()).data,
                "children": [serialize_node(child) for child in node["children"]],
            }
        return self.success([serialize_node(n) for n in tree])