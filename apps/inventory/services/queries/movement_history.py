from dataclasses import dataclass, field

from apps.inventory.models import StockMovement

__all__ = ["MovementHistoryEntry", "MovementHistory"]


@dataclass(frozen=True)
class MovementHistoryEntry:
    movement_id: str
    movement_type: str
    direction: str
    quantity: str
    reference_type: str
    reference_id: str
    occurred_at: str
    reason_id: str
    note: str


class MovementHistory:
    @staticmethod
    def for_product(tenant, product, warehouse=None, start=None, end=None, limit=None):
        qs = StockMovement.objects.for_tenant(tenant).active().for_product(product).chronological()
        if warehouse is not None:
            qs = qs.for_warehouse(warehouse)
        if start is not None or end is not None:
            qs = qs.between(start, end)
        if limit is not None:
            qs = qs[:limit]
        return qs

    @staticmethod
    def for_reference(tenant, reference_type, reference_id):
        return StockMovement.objects.for_tenant(tenant).active().for_reference(reference_type, reference_id).chronological()

    @staticmethod
    def entries_for_product(tenant, product, warehouse=None, start=None, end=None, limit=None):
        qs = MovementHistory.for_product(tenant, product, warehouse=warehouse, start=start, end=end, limit=limit)
        return [MovementHistoryEntry(movement_id=str(m.pk), movement_type=m.movement_type, direction=m.direction, quantity=str(m.quantity), reference_type=m.reference_type, reference_id=m.reference_id, occurred_at=m.occurred_at.isoformat(), reason_id=str(m.reason_id) if m.reason_id else "", note=m.note) for m in qs]

    @staticmethod
    def balance_explanation(tenant, product, warehouse):
        movements = MovementHistory.for_product(tenant, product, warehouse=warehouse)
        running = 0
        steps = []
        for movement in movements:
            if movement.direction == "in":
                running = running + movement.quantity
            elif movement.direction == "out":
                running = running - movement.quantity
            steps.append({"movement_id": str(movement.pk), "movement_type": movement.movement_type, "quantity": str(movement.quantity), "direction": movement.direction, "running_balance": str(running), "reference_type": movement.reference_type, "reference_id": movement.reference_id, "occurred_at": movement.occurred_at.isoformat()})
        return {"product_id": str(getattr(product, "pk", product)), "warehouse_id": str(getattr(warehouse, "pk", warehouse)), "final_balance": str(running), "steps": steps}