# apps/sales/api/views/availability.py

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.sales.api.permissions.order import CanViewOrders
from apps.sales.api.serializers.availability import AvailabilitySnapshotSerializer
from apps.sales.api.throttles import SalesReadThrottle
from apps.sales.api.views.base import SalesBaseViewSet
from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.availability.availability_query import AvailabilityQueryService
from apps.sales.services.integration.inventory_availability import InventoryAvailabilityIntegration

__all__ = ["AvailabilityViewSet"]


class AvailabilityViewSet(SalesBaseViewSet):
    serializer_class = AvailabilitySnapshotSerializer

    def get_permissions(self):
        return [CanViewOrders()]

    def get_throttles(self):
        return [SalesReadThrottle()]

    def _actor(self):
        return getattr(self.request, "sales_actor", None)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="product_id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH,
            ),
        ],
        responses={200: AvailabilitySnapshotSerializer},
    )
    @action(detail=False, methods=["get"], url_path="product/(?P<product_id>[^/.]+)")
    def product(self, request, product_id=None):
        warehouse_id = request.query_params.get("warehouse_id")
        data = AvailabilityQueryService.get_product_availability(
            actor=self._actor(),
            product_id=product_id,
            warehouse_id=warehouse_id,
        )
        return Response(data)

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="warehouse_id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH,
            ),
        ],
        responses={
            200: inline_serializer(
                name="WarehouseAvailabilityResponse",
                fields={
                    "warehouse_id": serializers.CharField(allow_null=True),
                    "on_hand": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "inventory_reserved": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "available_quantity": serializers.DecimalField(max_digits=18, decimal_places=3),
                },
            ),
        },
    )
    @action(detail=False, methods=["get"], url_path="warehouse/(?P<warehouse_id>[^/.]+)")
    def warehouse(self, request, warehouse_id=None):
        return Response(
            AvailabilityQueryService.get_warehouse_availability(
                actor=self._actor(),
                warehouse_id=warehouse_id,
            )
        )

    @extend_schema(
        request=inline_serializer(
            name="BulkAvailabilityRequest",
            fields={
                "product_ids": serializers.ListField(child=serializers.CharField()),
                "warehouse_id": serializers.CharField(required=False, allow_null=True),
            },
        ),
        responses={200: OpenApiTypes.OBJECT},
    )
    @action(detail=False, methods=["post"], url_path="bulk")
    def bulk(self, request):
        product_ids = request.data.get("product_ids") or []
        warehouse_id = request.data.get("warehouse_id")
        if not product_ids:
            return Response({"detail": "product_ids is required."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            AvailabilityQueryService.get_bulk_availability(
                actor=self._actor(),
                product_ids=product_ids,
                warehouse_id=warehouse_id,
            )
        )

    @extend_schema(
        request=inline_serializer(
            name="AvailabilityCheckRequest",
            fields={
                "product_id": serializers.CharField(allow_null=True),
                "quantity": serializers.CharField(),
                "warehouse_id": serializers.CharField(required=False, allow_null=True),
            },
        ),
        responses={
            200: inline_serializer(
                name="AvailabilityCheckResponse",
                fields={
                    "available": serializers.BooleanField(),
                    "available_quantity": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "requested": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "shortfall": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "backorder_permitted": serializers.BooleanField(),
                },
            ),
        },
    )
    @action(detail=False, methods=["post"], url_path="check")
    def check(self, request):
        product_id = request.data.get("product_id")
        quantity = request.data.get("quantity")
        warehouse_id = request.data.get("warehouse_id")
        if product_id is None or quantity is None:
            return Response({"detail": "product_id and quantity are required."}, status=status.HTTP_400_BAD_REQUEST)
        checker = AvailabilityChecker(actor=self._actor())
        return Response(
            checker.check_product(
                product_id=product_id,
                requested_quantity=quantity,
                warehouse_id=warehouse_id,
            )
        )

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name="product_id",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.PATH,
            ),
        ],
        responses={
            200: inline_serializer(
                name="InventorySnapshotResponse",
                fields={
                    "on_hand": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "reserved": serializers.DecimalField(max_digits=18, decimal_places=3),
                    "available": serializers.DecimalField(max_digits=18, decimal_places=3),
                },
            ),
        },
    )
    @action(detail=False, methods=["get"], url_path="inventory-snapshot/(?P<product_id>[^/.]+)")
    def inventory_snapshot(self, request, product_id=None):
        warehouse_id = request.query_params.get("warehouse_id")
        tenant = getattr(request, "tenant", None)
        snapshot = InventoryAvailabilityIntegration.get_product_snapshot(
            tenant=tenant,
            product=product_id,
            warehouse=warehouse_id,
        )
        return Response(snapshot)