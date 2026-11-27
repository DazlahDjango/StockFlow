from decimal import Decimal

from django.db.models import Sum

from apps.inventory.constants import ReservationStatus, TransferStatus
from apps.inventory.models import StockBalance, StockReservation, StockTransfer, StockTransferLine

__all__ = ["AvailabilityService", "AvailabilitySnapshot"]


from dataclasses import dataclass


@dataclass(frozen=True)
class AvailabilitySnapshot:
    product_id: str
    warehouse_id: str
    on_hand: Decimal
    reserved: Decimal
    available: Decimal
    incoming: Decimal


class AvailabilityService:
    @classmethod
    def snapshot(cls, *, tenant, product, warehouse=None):
        balances = StockBalance.objects.for_tenant(tenant).active().for_product(product)
        reservations = StockReservation.objects.for_tenant(tenant).active_reservations().for_product(product)
        if warehouse is not None:
            balances = balances.for_warehouse(warehouse)
            reservations = reservations.filter(warehouse=warehouse)
        on_hand = balances.aggregate(total=Sum("quantity_on_hand"))["total"] or Decimal("0")
        reserved = reservations.aggregate(total=Sum("quantity"))["total"] or Decimal("0")
        available = on_hand - reserved
        if available < 0:
            available = Decimal("0")
        incoming = cls._incoming(tenant=tenant, product=product, warehouse=warehouse)
        return AvailabilitySnapshot(product_id=str(getattr(product, "pk", product)), warehouse_id=str(getattr(warehouse, "pk", warehouse)) if warehouse is not None else "", on_hand=on_hand, reserved=reserved, available=available, incoming=incoming)

    @classmethod
    def _incoming(cls, *, tenant, product, warehouse):
        qs = StockTransferLine.objects.for_tenant(tenant).active().filter(product=product, transfer__status__in=(TransferStatus.APPROVED, TransferStatus.IN_TRANSIT))
        if warehouse is not None:
            qs = qs.filter(transfer__destination_warehouse=warehouse)
        total = qs.aggregate(total=Sum("quantity"))["total"]
        return total or Decimal("0")

    @classmethod
    def is_available(cls, *, tenant, product, warehouse, quantity):
        snapshot = cls.snapshot(tenant=tenant, product=product, warehouse=warehouse)
        return snapshot.available >= quantity