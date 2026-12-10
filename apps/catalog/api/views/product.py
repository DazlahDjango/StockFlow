# apps/catalog/api/views/product.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalog.api.filters import ProductFilter
from apps.catalog.api.serializers import (
    ProductCreateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import ProductNotFoundError
from apps.catalog.models import Product
from apps.catalog.services import (
    ActivationService,
    ArchivingService,
    ProductService,
    ProductVariantService,
    SoftDeleteService,
)

__all__ = ["ProductViewSet"]


class ProductViewSet(CatalogBaseViewSet):
    queryset = Product.objects.none()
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
        qs = ProductService.list_products(actor=actor, tenant=tenant)
        filtered = ProductFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        serializer = ProductCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        product = ProductService.create_product(actor=actor, tenant=tenant, payload=serializer.validated_data, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        serializer = ProductUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        product = ProductService.update_product(actor=actor, tenant=tenant, product=product, payload=serializer.validated_data, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        SoftDeleteService.soft_delete_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="publish")
    def publish(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ProductService.publish_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="discontinue")
    def discontinue(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ProductService.discontinue_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ArchivingService.archive_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="archive-cascade")
    def archive_cascade(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ArchivingService.cascade_archive_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = Product.objects.all_objects().for_tenant(tenant).filter(pk=pk).first()
        if product is None:
            raise ProductNotFoundError(details={"product_id": str(pk)})
        product = ProductService.restore_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ActivationService.activate_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        product = ActivationService.deactivate_product(actor=actor, tenant=tenant, product=product, request=request)
        return Response(ProductDetailSerializer(product, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["get"], url_path="variants")
    def variants(self, request, pk=None):
        from apps.catalog.api.serializers import ProductVariantListSerializer
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product = ProductService.get_product(actor=actor, tenant=tenant, product_id=pk)
        qs = ProductVariantService.list_variants(actor=actor, tenant=tenant, filters={"product": product})
        return self.list_response(ProductVariantListSerializer, qs, request, self.get_serializer_context(request))