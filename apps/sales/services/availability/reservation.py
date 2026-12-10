# apps/inventory/services/availability/reservation.py
# Reference only — confirm this matches your actual file before running sales tests.

from django.db import transaction
from django.utils import timezone

from apps.inventory.access.assertions import InventoryAssertions
from apps.inventory.constants import ReservationStatus
from apps.inventory.exceptions import (
    InsufficientAvailableStockError,
    ReservationExpiredError,
    ReservationInactiveError,
    ReservationNotFoundError,
)
from apps.inventory.models import StockBalance, StockReservation
from apps.inventory.services.audit.inventory_audit import InventoryAudit

__all__ = ["ReservationService"]


class ReservationService:
    @classmethod
    @transaction.atomic
    def create_reservation(cls, *, tenant, product, warehouse, quantity, reference_type, reference_id, expires_at=None, actor=None, metadata=None):
        InventoryAssertions.assert_reference_pair(reference_type, reference_id)
        balance = cls._lock_or_create_balance(tenant=tenant, product=product, warehouse=warehouse, actor=actor)
        existing = StockReservation.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, product=product, warehouse=warehouse, reference_type=reference_type, reference_id=str(reference_id)).first()
        InventoryAssertions.assert_reservation_reference_free(existing)
        available = balance.quantity_on_hand - balance.quantity_reserved
        if available < quantity:
            raise InsufficientAvailableStockError(details={"available": str(available), "requested": str(quantity)})
        reservation = StockReservation.objects.for_tenant(tenant).create(
            tenant=tenant,
            product=product,
            warehouse=warehouse,
            quantity=quantity,
            reference_type=reference_type,
            reference_id=str(reference_id),
            status=ReservationStatus.ACTIVE,
            expires_at=expires_at,
            created_by_id=getattr(actor, "user_id", None),
        )
        balance.quantity_reserved = balance.quantity_reserved + quantity
        balance.updated_by_id = getattr(actor, "user_id", None)
        balance.save(update_fields=["quantity_reserved", "updated_by", "updated_at"])
        InventoryAudit.record_reservation(reservation=reservation, actor=actor, tenant=tenant, event_code="inventory.reservation_created", metadata=metadata)
        return reservation

    @classmethod
    @transaction.atomic
    def release_reservation(cls, *, reservation, actor=None, metadata=None):
        reservation = cls._lock_active_reservation(reservation)
        balance = cls._lock_balance(reservation)
        balance.quantity_reserved = balance.quantity_reserved - reservation.quantity
        if balance.quantity_reserved < 0:
            balance.quantity_reserved = 0
        balance.updated_by_id = getattr(actor, "user_id", None)
        balance.save(update_fields=["quantity_reserved", "updated_by", "updated_at"])
        reservation.status = ReservationStatus.RELEASED
        reservation.updated_by_id = getattr(actor, "user_id", None)
        reservation.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_reservation(reservation=reservation, actor=actor, tenant=reservation.tenant, event_code="inventory.reservation_released", metadata=metadata)
        return reservation

    @classmethod
    @transaction.atomic
    def commit_reservation(cls, *, reservation, movement, actor=None, metadata=None):
        reservation = cls._lock_active_reservation(reservation)
        balance = cls._lock_balance(reservation)
        balance.quantity_reserved = balance.quantity_reserved - reservation.quantity
        if balance.quantity_reserved < 0:
            balance.quantity_reserved = 0
        balance.updated_by_id = getattr(actor, "user_id", None)
        balance.save(update_fields=["quantity_reserved", "updated_by", "updated_at"])
        reservation.status = ReservationStatus.COMMITTED
        reservation.committed_movement = movement
        reservation.updated_by_id = getattr(actor, "user_id", None)
        reservation.save(update_fields=["status", "committed_movement", "updated_by", "updated_at"])
        InventoryAudit.record_reservation(reservation=reservation, actor=actor, tenant=reservation.tenant, event_code="inventory.reservation_committed", metadata=metadata)
        return reservation

    @classmethod
    @transaction.atomic
    def expire_reservation(cls, *, reservation, actor=None, metadata=None):
        reservation = cls._lock_active_reservation(reservation, allow_expired=True)
        if reservation.expires_at is not None and reservation.expires_at > timezone.now():
            raise ReservationInactiveError(details={"expires_at": reservation.expires_at.isoformat()})
        balance = cls._lock_balance(reservation)
        balance.quantity_reserved = balance.quantity_reserved - reservation.quantity
        if balance.quantity_reserved < 0:
            balance.quantity_reserved = 0
        balance.updated_by_id = getattr(actor, "user_id", None)
        balance.save(update_fields=["quantity_reserved", "updated_by", "updated_at"])
        reservation.status = ReservationStatus.EXPIRED
        reservation.updated_by_id = getattr(actor, "user_id", None)
        reservation.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_reservation(reservation=reservation, actor=actor, tenant=reservation.tenant, event_code="inventory.reservation_expired", metadata=metadata)
        return reservation

    @staticmethod
    def _lock_or_create_balance(*, tenant, product, warehouse, actor):
        balance, created = StockBalance.objects.for_tenant(tenant).select_for_update().get_or_create(
            tenant=tenant,
            product=product,
            warehouse=warehouse,
            defaults={"created_by_id": getattr(actor, "user_id", None)},
        )
        if created:
            balance = StockBalance.objects.for_tenant(tenant).select_for_update().get(pk=balance.pk)
        return balance

    @staticmethod
    def _lock_active_reservation(reservation, *, allow_expired=False):
        locked = StockReservation.objects.for_tenant(reservation.tenant).select_for_update().filter(pk=reservation.pk).first()
        if locked is None:
            raise ReservationNotFoundError(details={"reservation_id": str(reservation.pk)})
        if locked.status != ReservationStatus.ACTIVE:
            raise ReservationInactiveError(details={"status": locked.status})
        if not allow_expired and locked.expires_at is not None and locked.expires_at <= timezone.now():
            raise ReservationExpiredError(details={"expires_at": locked.expires_at.isoformat()})
        return locked

    @staticmethod
    def _lock_balance(reservation):
        balance = StockBalance.objects.for_tenant(reservation.tenant).select_for_update().filter(
            tenant=reservation.tenant,
            product=reservation.product,
            warehouse=reservation.warehouse,
        ).first()
        if balance is None:
            balance = StockBalance.objects.for_tenant(reservation.tenant).create(
                tenant=reservation.tenant,
                product=reservation.product,
                warehouse=reservation.warehouse,
                quantity_on_hand=0,
                quantity_reserved=0,
            )
            balance = StockBalance.objects.for_tenant(reservation.tenant).select_for_update().get(pk=balance.pk)
        return balance