from decimal import Decimal

from django.db.models import Sum

from apps.inventory.constants import MovementDirection
from apps.inventory.models import StockBalance, StockMovement

__all__ = ["InvariantViolation", "LedgerInvariants"]


from dataclasses import dataclass, field


@dataclass(frozen=True)
class InvariantViolation:
    code: str
    balance_id: str
    product_id: str
    warehouse_id: str
    expected: str
    actual: str
    details: dict = field(default_factory=dict)


class LedgerInvariants:
    @staticmethod
    def derive_on_hand(*, tenant, product, warehouse):
        inbound = StockMovement.objects.for_tenant(tenant).active().filter(product=product, warehouse=warehouse, direction=MovementDirection.IN).aggregate(total=Sum("quantity"))["total"] or Decimal("0")
        outbound = StockMovement.objects.for_tenant(tenant).active().filter(product=product, warehouse=warehouse, direction=MovementDirection.OUT).aggregate(total=Sum("quantity"))["total"] or Decimal("0")
        return inbound - outbound

    @staticmethod
    def derive_reserved(*, tenant, product, warehouse):
        from apps.inventory.models import StockReservation
        from apps.inventory.constants import ReservationStatus
        total = StockReservation.objects.for_tenant(tenant).active().filter(product=product, warehouse=warehouse, status=ReservationStatus.ACTIVE).aggregate(total=Sum("quantity"))["total"] or Decimal("0")
        return total

    @classmethod
    def check_balance(cls, balance):
        expected_on_hand = cls.derive_on_hand(tenant=balance.tenant, product=balance.product, warehouse=balance.warehouse)
        expected_reserved = cls.derive_reserved(tenant=balance.tenant, product=balance.product, warehouse=balance.warehouse)
        violations = []
        if balance.quantity_on_hand != expected_on_hand:
            violations.append(InvariantViolation(code="on_hand_drift", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=str(expected_on_hand), actual=str(balance.quantity_on_hand)))
        if balance.quantity_reserved != expected_reserved:
            violations.append(InvariantViolation(code="reserved_drift", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=str(expected_reserved), actual=str(balance.quantity_reserved)))
        if balance.quantity_on_hand < 0:
            violations.append(InvariantViolation(code="negative_on_hand", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=">=0", actual=str(balance.quantity_on_hand)))
        if balance.quantity_reserved < 0:
            violations.append(InvariantViolation(code="negative_reserved", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=">=0", actual=str(balance.quantity_reserved)))
        if balance.quantity_reserved > balance.quantity_on_hand:
            violations.append(InvariantViolation(code="reserved_exceeds_on_hand", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=f"<={balance.quantity_on_hand}", actual=str(balance.quantity_reserved)))
        return violations

    @classmethod
    def check_all(cls, *, tenant):
        violations = []
        for balance in StockBalance.objects.for_tenant(tenant).active().iterator():
            violations.extend(cls.check_balance(balance))
        return violations

    @staticmethod
    def check_ledger_immutability_orphans(*, tenant):
        violations = []
        for balance in StockBalance.objects.for_tenant(tenant).active().iterator():
            if balance.last_movement_id is None:
                continue
            movement = StockMovement.objects.for_tenant(tenant).active().filter(pk=balance.last_movement_id).first()
            if movement is None:
                violations.append(InvariantViolation(code="orphan_last_movement", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected="existing movement", actual=str(balance.last_movement_id)))
                continue
            if movement.product_id != balance.product_id or movement.warehouse_id != balance.warehouse_id:
                violations.append(InvariantViolation(code="last_movement_mismatch", balance_id=str(balance.pk), product_id=str(balance.product_id), warehouse_id=str(balance.warehouse_id), expected=f"{balance.product_id}:{balance.warehouse_id}", actual=f"{movement.product_id}:{movement.warehouse_id}"))
        return violations