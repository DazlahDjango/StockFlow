# apps/catalog/api/views/unit_of_measure.py

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.catalog.api.filters import UnitOfMeasureFilter
from apps.catalog.api.serializers import (
    UnitOfMeasureCreateSerializer,
    UnitOfMeasureDetailSerializer,
    UnitOfMeasureListSerializer,
    UnitOfMeasureUpdateSerializer,
)
from apps.catalog.api.views.base import CatalogBaseViewSet
from apps.catalog.access.actor import require_catalog_actor
from apps.catalog.exceptions import UnitOfMeasureNotFoundError
from apps.catalog.models import UnitOfMeasure
from apps.catalog.services import ActivationService, SoftDeleteService, UnitOfMeasureService

__all__ = ["UnitOfMeasureViewSet"]


class UnitOfMeasureViewSet(CatalogBaseViewSet):
    queryset = UnitOfMeasure.objects.none()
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
        qs = UnitOfMeasureService.list_units_of_measure(actor=actor, tenant=tenant)
        filtered = UnitOfMeasureFilter(request.query_params, queryset=qs).qs if request.query_params else qs
        return self.list_response(UnitOfMeasureListSerializer, filtered, request, self.get_serializer_context(request))

    def retrieve(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        uom = UnitOfMeasureService.get_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure_id=pk)
        return Response(UnitOfMeasureDetailSerializer(uom, context=self.get_serializer_context(request)).data)

    def create(self, request):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        serializer = UnitOfMeasureCreateSerializer(data=request.data, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        uom = UnitOfMeasureService.create_unit_of_measure(actor=actor, tenant=tenant, payload=serializer.validated_data, request=request)
        return Response(UnitOfMeasureDetailSerializer(uom, context=self.get_serializer_context(request)).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        uom = UnitOfMeasureService.get_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure_id=pk)
        serializer = UnitOfMeasureUpdateSerializer(data=request.data, partial=True, context=self.get_serializer_context(request))
        serializer.is_valid(raise_exception=True)
        uom = UnitOfMeasureService.update_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom, payload=serializer.validated_data, request=request)
        return Response(UnitOfMeasureDetailSerializer(uom, context=self.get_serializer_context(request)).data)

    def update(self, request, pk=None):
        return self.partial_update(request, pk=pk)

    def destroy(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        uom = UnitOfMeasureService.get_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure_id=pk)
        SoftDeleteService.soft_delete_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom, request=request)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        uom = UnitOfMeasureService.get_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure_id=pk)
        uom = ActivationService.activate_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom, request=request)
        return Response(UnitOfMeasureDetailSerializer(uom, context=self.get_serializer_context(request)).data)

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        actor = require_catalog_actor(request)
        tenant = self.get_tenant(request)
        uom = UnitOfMeasure.objects.all_objects().for_tenant(tenant).filter(pk=pk).first()
        if uom is None:
            raise UnitOfMeasureNotFoundError(details={"unit_of_measure_id": str(pk)})
        uom = UnitOfMeasureService.restore_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom, request=request)
        return Response(UnitOfMeasureDetailSerializer(uom, context=self.get_serializer_context(request)).data)