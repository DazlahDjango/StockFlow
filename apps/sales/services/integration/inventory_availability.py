# apps/sales/services/integration/inventory_availability.py

from decimal import Decimal

from apps.inventory.services.availability import AvailabilityService, AvailabilitySnapshot
from apps.sales.exceptions import InventoryIntegrationError

__all__ = ["InventoryAvailabilityIntegration"]


class InventoryAvailabilityIntegration:
    @staticmethod
    def get_product_snapshot(*, tenant, product, warehouse=None):
        try:
            snapshot = AvailabilityService.get_snapshot(tenant=tenant, product=product, warehouse=warehouse)
        except Exception as exc:
            raise InventoryIntegrationError("Failed to fetch availability from inventory.", details={"reason": str(exc)}) from exc
        return InventoryAvailabilityIntegration._normalize(snapshot)

    @staticmethod
    def _normalize(snapshot):
        if snapshot is None:
            return {
                "on_hand": Decimal("0"),
                "reserved": Decimal("0"),
                "available": Decimal("0"),
            }
        if isinstance(snapshot, AvailabilitySnapshot):
            return {
                "on_hand": Decimal(str(snapshot.on_hand or 0)),
                "reserved": Decimal(str(snapshot.reserved or 0)),
                "available": Decimal(str(snapshot.available or 0)),
            }
        if isinstance(snapshot, dict):
            return {
                "on_hand": Decimal(str(snapshot.get("on_hand", 0))),
                "reserved": Decimal(str(snapshot.get("reserved", 0))),
                "available": Decimal(str(snapshot.get("available", 0))),
            }
        return {
            "on_hand": Decimal(str(getattr(snapshot, "on_hand", 0) or 0)),
            "reserved": Decimal(str(getattr(snapshot, "reserved", 0) or 0)),
            "available": Decimal(str(getattr(snapshot, "available", 0) or 0)),
        }

    @staticmethod
    def get_product_available(*, tenant, product, warehouse=None):
        snapshot = InventoryAvailabilityIntegration.get_product_snapshot(tenant=tenant, product=product, warehouse=warehouse)
        return snapshot["available"]

    @staticmethod
    def get_bulk_availability(*, tenant, product_ids, warehouse=None):
        return {product_id: InventoryAvailabilityIntegration.get_product_snapshot(tenant=tenant, product=product_id, warehouse=warehouse) for product_id in product_ids or []}