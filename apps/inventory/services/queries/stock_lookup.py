from decimal import Decimal

from django.db.models import Sum

from apps.inventory.constants import ReservationStatus
from apps.inventory.models import StockBalance, StockMovement, StockReservation

__all__ = ["StockLookup"]


class StockLookup:
    @staticmethod
    def balance(tenant, product, warehouse):
        return StockBalance.objects.for_tenant(tenant).active().filter(product=product, warehouse=warehouse).first()

    @staticmethod
    def balances_for_product(tenant, product):
        return StockBalance.objects.for_tenant(tenant).active().for_product(product)

    @staticmethod
    def balances_for_warehouse(tenant, warehouse):
        return StockBalance.objects.for_tenant(tenant).active().for_warehouse(warehouse)

    @staticmethod
    def on_hand(tenant, product, warehouse):
        balance = StockLookup.balance(tenant, product, warehouse)
        return balance.quantity_on_hand if balance is not None else Decimal("0")

    @staticmethod
    def reserved(tenant, product, warehouse):
        balance = StockLookup.balance(tenant, product, warehouse)
        if balance is not None:
            return balance.quantity_reserved
        total = StockReservation.objects.for_tenant(tenant).active().filter(product=product, warehouse=warehouse, status=ReservationStatus.ACTIVE).aggregate(total=Sum("quantity"))["total"]
        return total or Decimal("0")

    @staticmethod
    def available(tenant, product, warehouse):
        on_hand = StockLookup.on_hand(tenant, product, warehouse)
        reserved = StockLookup.reserved(tenant, product, warehouse)
        value = on_hand - reserved
        return value if value > 0 else Decimal("0")

    @staticmethod
    def total_on_hand(tenant, product):
        total = StockBalance.objects.for_tenant(tenant).active().for_product(product).aggregate(total=Sum("quantity_on_hand"))["total"]
        return total or Decimal("0")

    @staticmethod
    def total_reserved(tenant, product):
        total = StockBalance.objects.for_tenant(tenant).active().for_product(product).aggregate(total=Sum("quantity_reserved"))["total"]
        return total or Decimal("0")

    @staticmethod
    def total_available(tenant, product):
        value = StockLookup.total_on_hand(tenant, product) - StockLookup.total_reserved(tenant, product)
        return value if value > 0 else Decimal("0")

    @staticmethod
    def active_reservations(tenant, product, warehouse=None):
        qs = StockReservation.objects.for_tenant(tenant).active().filter(product=product, status=ReservationStatus.ACTIVE)
        if warehouse is not None:
            qs = qs.filter(warehouse=warehouse)
        return qs

    @staticmethod
    def low_stock(tenant, threshold):
        return StockBalance.objects.for_tenant(tenant).active().below_quantity(threshold).with_product_and_warehouse()