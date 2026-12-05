from dataclasses import dataclass, field

from django.db import transaction

from apps.inventory.models import StockBalance
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.services.reconciliation.invariants import InvariantViolation, LedgerInvariants

__all__ = ["ReconciliationService", "ReconciliationReport"]


@dataclass(frozen=True)
class ReconciliationReport:
    tenant_id: str
    total_balances: int
    violations: list
    repairable: bool = False


class ReconciliationService:
    @classmethod
    def run(cls, *, tenant, actor=None, metadata=None):
        violations = LedgerInvariants.check_all(tenant=tenant)
        violations.extend(LedgerInvariants.check_ledger_immutability_orphans(tenant=tenant))
        report = ReconciliationReport(tenant_id=str(tenant.pk), total_balances=StockBalance.objects.for_tenant(tenant).active().count(), violations=violations, repairable=False)
        InventoryAudit.record(event_code="inventory.reconciliation_completed", actor=actor, tenant=tenant, target_type="inventory.reconciliation", target_id=str(tenant.pk), metadata={"violation_count": len(violations), "codes": sorted({v.code for v in violations}), **(metadata or {})})
        return report

    @classmethod
    def check_balance(cls, *, balance):
        violations = LedgerInvariants.check_balance(balance)
        return violations

    @classmethod
    @transaction.atomic
    def repair_from_ledger(cls, *, balance, actor=None, metadata=None):
        expected_on_hand = LedgerInvariants.derive_on_hand(tenant=balance.tenant, product=balance.product, warehouse=balance.warehouse)
        expected_reserved = LedgerInvariants.derive_reserved(tenant=balance.tenant, product=balance.product, warehouse=balance.warehouse)
        before = {"quantity_on_hand": str(balance.quantity_on_hand), "quantity_reserved": str(balance.quantity_reserved)}
        balance.quantity_on_hand = expected_on_hand
        balance.quantity_reserved = expected_reserved
        balance.updated_by_id = getattr(actor, "user_id", None)
        balance.save(update_fields=["quantity_on_hand", "quantity_reserved", "updated_by", "updated_at"])
        InventoryAudit.record_balance(balance=balance, actor=actor, tenant=balance.tenant, before=before, event_code="inventory.balance_repaired", metadata=metadata)
        return balance