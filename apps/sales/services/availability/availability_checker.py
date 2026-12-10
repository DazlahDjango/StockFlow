# apps/sales/services/availability/availability_checker.py

from decimal import Decimal

from apps.sales.access.assertions import SalesAssertions
from apps.sales.constants import ReservationStatus
from apps.sales.exceptions import InsufficientAvailability
from apps.sales.services.availability.availability_policy import AvailabilityPolicyService
from apps.sales.services.availability.availability_query import AvailabilityQueryService

__all__ = ["AvailabilityChecker"]


class AvailabilityChecker:
    def __init__(self, *, actor):
        self.actor = actor

    def check_product(self, *, product_id, requested_quantity, warehouse_id=None, allow_backorder=None):
        permitted_backorder = AvailabilityPolicyService.allow_backorder(self.actor) if allow_backorder is None else bool(allow_backorder)
        if product_id is None:
            requested = Decimal(str(requested_quantity or 0))
            return {
                "product_id": None,
                "warehouse_id": warehouse_id,
                "requested": requested,
                "available_quantity": Decimal("0"),
                "shortfall": requested,
                "available": requested == 0 or permitted_backorder,
                "backorder_permitted": permitted_backorder,
            }
        snapshot = AvailabilityQueryService.get_product_availability(actor=self.actor, product_id=product_id, warehouse_id=warehouse_id)
        available = snapshot["available_quantity"]
        requested = Decimal(str(requested_quantity or 0))
        shortfall = max(requested - available, Decimal("0"))
        available_flag = shortfall == 0 or permitted_backorder
        return {
            "product_id": product_id,
            "warehouse_id": warehouse_id,
            "requested": requested,
            "available_quantity": available,
            "shortfall": shortfall,
            "available": available_flag,
            "backorder_permitted": permitted_backorder,
        }

    def check_line(self, line):
        SalesAssertions.assert_order_line_in_tenant(self.actor, line)
        if line.product_id is None:
            requested = line.quantity_ordered or Decimal("0")
            return {"line_id": str(line.pk), "sku": line.sku, "available": False, "available_quantity": Decimal("0"), "requested": requested, "shortfall": requested}
        warehouse_id = line.warehouse_id or getattr(line.order, "warehouse_id", None)
        snapshot = self.check_product(product_id=line.product_id, requested_quantity=line.quantity_ordered, warehouse_id=warehouse_id)
        snapshot.update({"line_id": str(line.pk), "sku": line.sku})
        return snapshot

    def check_order(self, order):
        SalesAssertions.assert_order_in_tenant(self.actor, order)
        results = []
        all_available = True
        for line in order.lines.active().ordered_by_position():
            result = self.check_line(line)
            if not result["available"]:
                all_available = False
            results.append(result)
        return {"order_id": str(order.pk), "available": all_available, "lines": results}

    def assert_sufficient(self, *, product_id, requested_quantity, warehouse_id=None, allow_backorder=None):
        result = self.check_product(product_id=product_id, requested_quantity=requested_quantity, warehouse_id=warehouse_id, allow_backorder=allow_backorder)
        if not result["available"]:
            raise InsufficientAvailability(
                "Insufficient availability for the requested quantity.",
                details={"product_id": product_id, "requested": str(result["requested"]), "available": str(result["available_quantity"]), "shortfall": str(result["shortfall"])},
            )
        return result

    def assert_order_sufficient(self, order):
        result = self.check_order(order)
        if not result["available"]:
            failing = [line for line in result["lines"] if not line["available"]]
            raise InsufficientAvailability(
                "Insufficient availability for one or more order lines.",
                details={"order_id": str(order.pk), "failing_lines": [line["line_id"] for line in failing]},
            )
        return result