# apps/catalog/api/views/product_attribute.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalog.api.filters import ProductAttributeFilter, ProductAttributeValueFilter
from apps.catalog.api.serializers import (
    ProductAttributeCreateSerializer,
    ProductAttributeDetailSerializer,
    ProductAttributeListSerializer,
    ProductAttributeUpdateSerializer,
    ProductAttributeValueCreateSerializer,
    ProductAttributeValueDetailSerializer,
    ProductAttributeValueListSerializer,
    ProductAttributeValueUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import ProductAttributeNotFoundError
from apps.catalog.models import Product, ProductAttribute, ProductAttributeValue, ProductVariant
from apps.catalog.services import ActivationService, ProductAttributeService, ProductAttributeValueService, SoftDeleteService

__all__ = ["ProductAttributeViewSet", "ProductAttributeValueViewSet"]


class ProductAttributeViewSet(CatalogBaseViewSet):
    queryset = ProductAttribute.objects.none()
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
        qs = ProductAttributeService.list_attributes(actor=actor, tenant=tenant)
        filtered = ProductAttributeFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductAttributeListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id=pk)
        return Response(ProductAttributeDetailSerializer(attribute, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        serializer = ProductAttributeCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        attribute = ProductAttributeService.create_attribute(actor=actor, tenant=tenant, payload=serializer.validated_data, request=request)
        return Response(ProductAttributeDetailSerializer(attribute, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id=pk)
        serializer = ProductAttributeUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        attribute = ProductAttributeService.update_attribute(actor=actor, tenant=tenant, attribute=attribute, payload=serializer.validated_data, request=request)
        return Response(ProductAttributeDetailSerializer(attribute, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id=pk)
        SoftDeleteService.soft_delete_attribute(actor=actor, tenant=tenant, attribute=attribute, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id=pk)
        attribute = ActivationService.activate_attribute(actor=actor, tenant=tenant, attribute=attribute, request=request)
        return Response(ProductAttributeDetailSerializer(attribute, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttribute.objects.all_objects().for_tenant(tenant).filter(pk=pk).first()
        if attribute is None:
            raise ProductAttributeNotFoundError(details={"attribute_id": str(pk)})
        attribute = ProductAttributeService.restore_attribute(actor=actor, tenant=tenant, attribute=attribute, request=request)
        return Response(ProductAttributeDetailSerializer(attribute, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["get"], url_path="values")
    def values(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        attribute = ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id=pk)
        qs = ProductAttributeValue.objects.for_tenant(tenant).for_attribute(attribute).ordered()
        filtered = ProductAttributeValueFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductAttributeValueListSerializer, filtered, request, self.get_serializer_context(request))


class ProductAttributeValueViewSet(CatalogBaseViewSet):
    queryset = ProductAttributeValue.objects.none()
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
        qs = ProductAttributeValue.objects.for_tenant(tenant).ordered()
        filtered = ProductAttributeValueFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(ProductAttributeValueListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        value = ProductAttributeValue.objects.for_tenant(tenant).filter(pk=pk).first()
        if value is None:
            from apps.catalog.exceptions import ProductAttributeNotFoundError as _E
            raise _E(details={"attribute_value_id": str(pk)})
        return Response(ProductAttributeValueDetailSerializer(value, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        serializer = ProductAttributeValueCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        attribute = ProductAttribute.objects.for_tenant(tenant).filter(pk=data["attribute"]).first()
        if attribute is None:
            raise ProductAttributeNotFoundError(details={"attribute_id": str(data["attribute"])})
        product = None
        variant = None
        if data.get("product"):
            product = Product.objects.for_tenant(tenant).filter(pk=data["product"]).first()
            if product is None:
                from apps.catalog.exceptions import ProductNotFoundError
                raise ProductNotFoundError(details={"product_id": str(data["product"])})
        if data.get("variant"):
            variant = ProductVariant.objects.for_tenant(tenant).filter(pk=data["variant"]).first()
            if variant is None:
                from apps.catalog.exceptions import ProductVariantNotFoundError
                raise ProductVariantNotFoundError(details={"variant_id": str(data["variant"])})
        payload = {k: v for k, v in data.items() if k not in ("attribute", "product", "variant")}
        value = ProductAttributeValueService.set_attribute_value(
            actor=actor,
            tenant=tenant,
            attribute=attribute,
            product=product,
            variant=variant,
            payload=payload,
            request=request,
        )
        return Response(ProductAttributeValueDetailSerializer(value, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        value = ProductAttributeValue.objects.for_tenant(tenant).filter(pk=pk).first()
        if value is None:
            raise ProductAttributeNotFoundError(details={"attribute_value_id": str(pk)})
        serializer = ProductAttributeValueUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        value = ProductAttributeValueService.set_attribute_value(
            actor=actor,
            tenant=tenant,
            attribute=value.attribute,
            product=value.product,
            variant=value.variant,
            payload=serializer.validated_data,
            request=request,
        )
        return Response(ProductAttributeValueDetailSerializer(value, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        value = ProductAttributeValue.objects.for_tenant(tenant).filter(pk=pk).first()
        if value is None:
            raise ProductAttributeNotFoundError(details={"attribute_value_id": str(pk)})
        SoftDeleteService.soft_delete_attribute_value(actor=actor, tenant=tenant, value=value, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)