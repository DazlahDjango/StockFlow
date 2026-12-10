# apps/catalog/api/views/category.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.catalog.api.filters import CategoryFilter
from apps.catalog.api.pagination import CatalogPageNumberPagination
from apps.catalog.api.permissions import CatalogPolicyPermission, CatalogTenantPermission
from apps.catalog.api.serializers import (
    CategoryCreateSerializer,
    CategoryDetailSerializer,
    CategoryListSerializer,
    CategoryUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import CategoryNotFoundError
from apps.catalog.models import Category
from apps.catalog.services import ActivationService, ArchivingService, CategoryService, SoftDeleteService

__all__ = ["CategoryViewSet"]


class CategoryViewSet(CatalogBaseViewSet):
    queryset = Category.objects.none()
    catalog_required_policies = ()
    catalog_write_scope = "cat--write"

    def get_serializer_context(self, request):
        return {
            "request": request,
            "tenant": self.get_tenant(request),
            "actor": self.get_actor(request),
        }

    def list(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        qs = CategoryService.list_categories(actor=actor, tenant=tenant)
        filtered = CategoryFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(CategoryListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        serializer = CategoryCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        category = CategoryService.create_category(actor=actor, tenant=tenant, payload=serializer.validated_data, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        serializer = CategoryUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        category = CategoryService.update_category(actor=actor, tenant=tenant, category=category, payload=serializer.validated_data, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        SoftDeleteService.soft_delete_category(actor=actor, tenant=tenant, category=category, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        category = ArchivingService.archive_category(actor=actor, tenant=tenant, category=category, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        category = ActivationService.activate_category(actor=actor, tenant=tenant, category=category, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        category = ActivationService.deactivate_category(actor=actor, tenant=tenant, category=category, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        category = Category.objects.all_objects().for_tenant(tenant).filter(pk=pk).first()
        if category is None:
            raise CategoryNotFoundError(details={"category_id": str(pk)})
        category = CategoryService.restore_category(actor=actor, tenant=tenant, category=category, request=request)
        return Response(CategoryDetailSerializer(category, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["get"], url_path="children")
    def children(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        parent = CategoryService.get_category(actor=actor, tenant=tenant, category_id=pk)
        children = Category.objects.for_tenant(tenant).children_of(parent).ordered()
        return self.list_response(CategoryListSerializer, children, request, self.get_serializer_context(request))