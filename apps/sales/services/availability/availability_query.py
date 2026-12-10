# apps/sales/services/availability/availability_query.py

from decimal import Decimal

from django.db.models import Sum

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import ReservationStatus
from apps.sales.models import Reservation

__all__ = ["AvailabilityQueryService"]


class AvailabilityQueryService:
    @staticmethod
    def _inventory_available(*, actor, product_id, warehouse_id=None):
        from apps.inventory.models import StockBalance
        qs = StockBalance.objects.for_tenant(actor.tenant_id).filter(product_id=product_id, is_deleted=False)
        if warehouse_id is not None:
            qs = qs.filter(warehouse_id=warehouse_id)
        aggregate = qs.aggregate(total=Sum("quantity_on_hand"), reserved=Sum("quantity_reserved"))
        on_hand = aggregate.get("total") or Decimal("0")
        reserved = aggregate.get("reserved") or Decimal("0")
        return on_hand, reserved

    @staticmethod
    def _sales_reserved(*, actor, product_id, warehouse_id=None):
        qs = Reservation.objects.for_tenant(actor.tenant_id).active().filter(
            product_id=product_id,
            stock_reservation__isnull=True,
        )
        if warehouse_id is not None:
            qs = qs.filter(warehouse_id=warehouse_id)
        aggregate = qs.aggregate(total=Sum("quantity_reserved"), consumed=Sum("quantity_consumed"), released=Sum("quantity_released"))
        total_reserved = aggregate.get("total") or Decimal("0")
        consumed = aggregate.get("consumed") or Decimal("0")
        released = aggregate.get("released") or Decimal("0")
        return max(total_reserved - consumed - released, Decimal("0"))

    @staticmethod
    def get_product_availability(*, actor, product_id, warehouse_id=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        if product_id is None:
            return {"product_id": None, "available_quantity": Decimal("0"), "on_hand": Decimal("0"), "reserved": Decimal("0")}
        on_hand, inventory_reserved = AvailabilityQueryService._inventory_available(actor=actor, product_id=product_id, warehouse_id=warehouse_id)
        sales_reserved = AvailabilityQueryService._sales_reserved(actor=actor, product_id=product_id, warehouse_id=warehouse_id)
        available = on_hand - inventory_reserved - sales_reserved
        return {
            "product_id": product_id,
            "warehouse_id": warehouse_id,
            "on_hand": on_hand,
            "inventory_reserved": inventory_reserved,
            "sales_reserved": sales_reserved,
            "available_quantity": available if available > Decimal("0") else Decimal("0"),
        }

    @staticmethod
    def get_warehouse_availability(*, actor, warehouse_id):
        from apps.inventory.models import StockBalance
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        qs = StockBalance.objects.for_tenant(actor.tenant_id).filter(warehouse_id=warehouse_id, is_deleted=False)
        aggregate = qs.aggregate(on_hand=Sum("quantity_on_hand"), reserved=Sum("quantity_reserved"))
        on_hand = aggregate.get("on_hand") or Decimal("0")
        reserved = aggregate.get("reserved") or Decimal("0")
        return {
            "warehouse_id": warehouse_id,
            "on_hand": on_hand,
            "inventory_reserved": reserved,
            "available_quantity": max(on_hand - reserved, Decimal("0")),
        }

    @staticmethod
    def get_bulk_availability(*, actor, product_ids, warehouse_id=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        results = {}
        for product_id in product_ids or []:
            results[product_id] = AvailabilityQueryService.get_product_availability(actor=actor, product_id=product_id, warehouse_id=warehouse_id)
        return results

    @staticmethod
    def get_order_pending_availability(*, actor, order):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        SalesAssertions.assert_order_in_tenant(actor, order)
        results = []
        for line in order.lines.active().ordered_by_position():
            if line.product_id is None:
                results.append({"line_id": str(line.pk), "sku": line.sku, "available_quantity": Decimal("0"), "requested": line.quantity_ordered, "shortfall": line.quantity_ordered})
                continue
            snapshot = AvailabilityQueryService.get_product_availability(actor=actor, product_id=line.product_id, warehouse_id=line.warehouse_id or order.warehouse_id)
            requested = line.quantity_ordered - (line.quantity_reserved or Decimal("0"))
            shortfall = max(requested - snapshot["available_quantity"], Decimal("0"))
            results.append({
                "line_id": str(line.pk),
                "sku": line.sku,
                "requested": line.quantity_ordered,
                "available_quantity": snapshot["available_quantity"],
                "shortfall": shortfall,
            })
        return results