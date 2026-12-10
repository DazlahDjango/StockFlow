# apps/sales/api/serializers/reservation.py

from rest_framework import serializers

from apps.sales.api.serializers.base import ActorContextMixin, TenantScopedSerializerMixin
from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation

__all__ = [
    "ReservationListSerializer",
    "ReservationDetailSerializer",
    "ReservationCreateSerializer",
    "ReservationReleaseSerializer",
]


class ReservationListSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            "id",
            "order_id",
            "line_id",
            "product_id",
            "warehouse_id",
            "reference",
            "status",
            "quantity_reserved",
            "quantity_consumed",
            "quantity_released",
            "expires_at",
            "released_at",
            "consumed_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReservationDetailSerializer(TenantScopedSerializerMixin, serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = (
            "id",
            "tenant_id",
            "order_id",
            "line_id",
            "product_id",
            "product_variant_id",
            "warehouse_id",
            "stock_reservation_id",
            "reference",
            "status",
            "quantity_reserved",
            "quantity_consumed",
            "quantity_released",
            "expires_at",
            "released_at",
            "consumed_at",
            "release_reason",
            "notes",
            "metadata",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class ReservationCreateSerializer(ActorContextMixin, serializers.Serializer):
    order_id = serializers.IntegerField()
    line_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3, required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)

    def create(self, validated_data):
        from apps.sales.models import SalesOrder
        from apps.sales.services.reservation.reservation_creation import ReservationCreationService
        actor = self.get_actor()
        if actor is None:
            raise serializers.ValidationError("Authenticated actor is required.")
        request = self.context.get("request")
        order = SalesOrder.objects.for_tenant(actor.tenant_id).active().filter(pk=validated_data["order_id"]).first()
        if order is None:
            raise serializers.ValidationError("Sales order not found.")
        if validated_data.get("line_id"):
            line = order.lines.active().filter(pk=validated_data["line_id"]).first()
            if line is None:
                raise serializers.ValidationError("Order line not found.")
            return ReservationCreationService.reserve_line(actor=actor, order=order, line=line, quantity=validated_data.get("quantity"), request=request, expires_at=validated_data.get("expires_at"))
        return ReservationCreationService.reserve_order(actor=actor, order=order, request=request, expires_at=validated_data.get("expires_at"))


class ReservationReleaseSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)
    quantity = serializers.DecimalField(max_digits=18, decimal_places=3, required=False)