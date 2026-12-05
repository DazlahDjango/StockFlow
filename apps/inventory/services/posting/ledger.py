from decimal import Decimal

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.inventory.access.assertions import InventoryAssertions
from apps.inventory.constants import MovementDirection, MovementType, ReferenceType
from apps.inventory.exceptions import BalanceConcurrencyError, IdempotencyConflictError, InsufficientStockError, InventoryTenantMismatch, MovementTypeDirectionMismatchError, ReferenceAlreadyClaimedError
from apps.inventory.models import MovementReference, StockBalance, StockMovement
from apps.inventory.services.audit.inventory_audit import InventoryAudit
from apps.inventory.validators import validate_idempotency_key, validate_movement_reference, validate_movement_type_direction, validate_positive_quantity

__all__ = ["LedgerService", "MovementRequest", "MovementResult"]

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MovementRequest:
    tenant: object
    product: object
    warehouse: object
    movement_type: str
    quantity: Decimal
    reference_type: str
    reference_id: str
    occurred_at: object = None
    reason: object = None
    note: str = ""
    idempotency_key: str = ""
    actor: object = None
    metadata: dict = field(default_factory=dict)


@dataclass(frozen=True)
class MovementResult:
    movement: StockMovement
    balance: StockBalance
    reference: MovementReference
    idempotent_replay: bool = False


class LedgerService:
    @classmethod
    def post(cls, request: MovementRequest):
        validate_positive_quantity(request.quantity)
        validate_movement_reference(request.reference_id)
        if not request.idempotency_key:
            raise IdempotencyConflictError("Idempotency key is required.")
        validate_idempotency_key(request.idempotency_key)
        direction = cls._direction_for(request.movement_type)
        validate_movement_type_direction(request.movement_type, direction)
        InventoryAssertions.assert_tenant(request.actor, request.tenant.pk) if request.actor is not None else None
        InventoryAssertions.assert_product_in_tenant(request.actor, request.product) if request.actor is not None else None
        InventoryAssertions.assert_warehouse_in_tenant(request.actor, request.warehouse) if request.actor is not None else None
        if request.reason is not None:
            InventoryAssertions.assert_reason_matches_movement(request.reason, request.movement_type)
            InventoryAssertions.assert_reason_active(request.reason)
        occurred_at = request.occurred_at or timezone.now()
        try:
            with transaction.atomic():
                reference = cls._claim_reference(request)
                if reference.claimed_at is not None and reference.result_summary:
                    return cls._replay(request, reference)
                balance = cls._lock_or_create_balance(request)
                movement = cls._write_movement(request, direction, occurred_at)
                cls._apply_to_balance(balance, movement)
                cls._finalize_reference(reference, movement, balance)
                cls._audit(request, movement, balance)
                return MovementResult(movement=movement, balance=balance, reference=reference, idempotent_replay=False)
        except IntegrityError as exc:
            raise BalanceConcurrencyError(details={"reason": "integrity_error", "error": str(exc)}) from exc

    @staticmethod
    def _direction_for(movement_type):
        from apps.inventory.constants import MOVEMENT_TYPE_DIRECTION
        direction = MOVEMENT_TYPE_DIRECTION.get(movement_type)
        if direction is None:
            raise MovementTypeDirectionMismatchError(details={"movement_type": movement_type})
        return direction

    @staticmethod
    def _claim_reference(request):
        try:
            reference, created = MovementReference.objects.for_tenant(request.tenant).select_for_update().get_or_create(
                tenant=request.tenant,
                idempotency_key=request.idempotency_key,
                defaults={"reference_type": request.reference_type, "reference_id": request.reference_id, "created_by_id": getattr(request.actor, "user_id", None)},
            )
        except IntegrityError:
            reference = MovementReference.objects.for_tenant(request.tenant).select_for_update().get(tenant=request.tenant, idempotency_key=request.idempotency_key)
            created = False
        if not created and (reference.reference_type != request.reference_type or reference.reference_id != request.reference_id):
            raise ReferenceAlreadyClaimedError(details={"idempotency_key": request.idempotency_key})
        return reference

    @staticmethod
    def _lock_or_create_balance(request):
        balance, created = StockBalance.objects.for_tenant(request.tenant).select_for_update().get_or_create(
            tenant=request.tenant,
            product=request.product,
            warehouse=request.warehouse,
            defaults={"created_by_id": getattr(request.actor, "user_id", None)},
        )
        if created:
            balance = StockBalance.objects.for_tenant(request.tenant).select_for_update().get(pk=balance.pk)
        return balance

    @staticmethod
    def _write_movement(request, direction, occurred_at):
        movement = StockMovement(
            tenant=request.tenant,
            product=request.product,
            warehouse=request.warehouse,
            movement_type=request.movement_type,
            direction=direction,
            quantity=request.quantity,
            reference_type=request.reference_type,
            reference_id=request.reference_id,
            reason=request.reason,
            note=request.note,
            occurred_at=occurred_at,
            idempotency_key=request.idempotency_key,
            created_by_id=getattr(request.actor, "user_id", None),
        )
        movement.full_clean()
        movement.save()
        return movement

    @staticmethod
    def _apply_to_balance(balance, movement):
        if movement.direction == MovementDirection.IN:
            balance.quantity_on_hand = balance.quantity_on_hand + movement.quantity
        elif movement.direction == MovementDirection.OUT:
            if balance.quantity_on_hand < movement.quantity:
                raise InsufficientStockError(details={"on_hand": str(balance.quantity_on_hand), "requested": str(movement.quantity)})
            balance.quantity_on_hand = balance.quantity_on_hand - movement.quantity
        balance.last_movement = movement
        balance.updated_by = movement.created_by
        balance.save(update_fields=["quantity_on_hand", "last_movement", "updated_by", "updated_at"])
        if balance.quantity_on_hand < 0:
            raise InventoryTenantMismatch("Balance dropped below zero.")

    @staticmethod
    def _finalize_reference(reference, movement, balance):
        reference.claimed_at = timezone.now()
        reference.result_summary = {"movement_id": str(movement.pk), "balance_id": str(balance.pk), "quantity_on_hand": str(balance.quantity_on_hand)}
        reference.save(update_fields=["claimed_at", "result_summary", "updated_at"])

    @staticmethod
    def _replay(request, reference):
        summary = reference.result_summary or {}
        movement = StockMovement.objects.for_tenant(request.tenant).get(pk=summary.get("movement_id"))
        balance = StockBalance.objects.for_tenant(request.tenant).get(pk=summary.get("balance_id"))
        return MovementResult(movement=movement, balance=balance, reference=reference, idempotent_replay=True)

    @staticmethod
    def _audit(request, movement, balance):
        InventoryAudit.record_movement(movement=movement, actor=request.actor, tenant=request.tenant, event_code=request.metadata.get("audit_event", "inventory.movement_recorded"), metadata=request.metadata)