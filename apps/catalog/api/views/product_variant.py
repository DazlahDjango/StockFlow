# apps/catalog/api/views/product_variant.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalog.api.filters import ProductVariantFilter
from apps.catalog.api.serializers import (
    ProductVariantCreateSerializer,
    ProductVariantDetailSerializer,
    ProductVariantListSerializer,
    ProductVariantUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import ProductNotFoundError, ProductVariantNotFoundError
from apps.catalog.models import Product, ProductVariant
from apps.catalog.services import ActivationService, ArchivingService, ProductService, ProductVariantService, SoftDeleteService

__all__ = ["ProductVariantViewSet"]


class ProductVariantViewSet(CatalogBaseViewSet):
    queryset = ProductVariant.objects.none()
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
        qs = ProductVariantService.list_variants(actor=actor, tenant=tenant)
        filtered = ProductVariantFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductVariantListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product_id = request.data.get("product")
        if not product_id:
            return Response({"error": {"code": "validation_error", "message": "Product is required.", "status": 400}}, status=status.HTTP_400_BAD_REQUEST)
        product = Product.objects.for_tenant(tenant).filter(pk=product_id).first()
        if product is None:
            raise ProductNotFoundError(details={"product_id": str(product_id)})
        serializer = ProductVariantCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        variant = ProductVariantService.create_variant(actor=actor, tenant=tenant, product=product, payload=serializer.validated_data, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        serializer = ProductVariantUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        variant = ProductVariantService.update_variant(actor=actor, tenant=tenant, variant=variant, payload=serializer.validated_data, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        SoftDeleteService.soft_delete_variant(actor=actor, tenant=tenant, variant=variant, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        variant = ActivationService.activate_variant(actor=actor, tenant=tenant, variant=variant, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="deactivate")
    def deactivate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        variant = ActivationService.deactivate_variant(actor=actor, tenant=tenant, variant=variant, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariantService.get_variant(actor=actor, tenant=tenant, variant_id=pk)
        variant = ArchivingService.archive_variant(actor=actor, tenant=tenant, variant=variant, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        variant = ProductVariant.objects.all_objects().for_tenant(tenant).filter(pk=pk).first()
        if variant is None:
            raise ProductVariantNotFoundError(details={"variant_id": str(pk)})
        variant = ProductVariantService.restore_variant(actor=actor, tenant=tenant, variant=variant, request=request)
        return Response(ProductVariantDetailSerializer(variant, context=self.get_serializer_context(request)).data)