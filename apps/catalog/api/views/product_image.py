# apps/catalog/api/views/product_image.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalog.api.filters import ProductImageFilter
from apps.catalog.api.serializers import (
    ProductImageCreateSerializer,
    ProductImageDetailSerializer,
    ProductImageListSerializer,
    ProductImageUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import ProductImageNotFoundError, ProductNotFoundError
from apps.catalog.models import Product, ProductImage
from apps.catalog.services import ProductImageService, SoftDeleteService

__all__ = ["ProductImageViewSet"]


class ProductImageViewSet(CatalogBaseViewSet):
    queryset = ProductImage.objects.none()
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
        qs = ProductImageService.list_images(actor=actor, tenant=tenant)
        filtered = ProductImageFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductImageListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        image = ProductImageService.get_image(actor=actor, tenant=tenant, image_id=pk)
        return Response(ProductImageDetailSerializer(image, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        product_id = request.data.get("product")
        if not product_id:
            return Response({"error": {"code": "validation_error", "message": "Product is required.", "status": 400}}, status=status.HTTP_400_BAD_REQUEST)
        product = Product.objects.for_tenant(tenant).filter(pk=product_id).first()
        if product is None:
            raise ProductNotFoundError(details={"product_id": str(product_id)})
        serializer = ProductImageCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        image = ProductImageService.add_image(actor=actor, tenant=tenant, product=product, payload=serializer.validated_data, request=request)
        return Response(ProductImageDetailSerializer(image, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        image = ProductImageService.get_image(actor=actor, tenant=tenant, image_id=pk)
        serializer = ProductImageUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        image = ProductImageService.update_image(actor=actor, tenant=tenant, image=image, payload=serializer.validated_data, request=request)
        return Response(ProductImageDetailSerializer(image, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        image = ProductImageService.get_image(actor=actor, tenant=tenant, image_id=pk)
        SoftDeleteService.soft_delete_image(actor=actor, tenant=tenant, image=image, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="set-primary")
    def set_primary(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        image = ProductImageService.get_image(actor=actor, tenant=tenant, image_id=pk)
        image = ProductImageService.set_primary_image(actor=actor, tenant=tenant, image=image, request=request)
        return Response(ProductImageDetailSerializer(image, context=self.get_serializer_context(request)).data)