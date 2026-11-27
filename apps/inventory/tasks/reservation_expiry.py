from django.utils import timezone
from celery import shared_task

from apps.inventory.models import StockReservation
from apps.inventory.services.availability import ReservationService

__all__ = ["expire_due_reservations"]


@shared_task(name="inventory.expire_due_reservations")
def expire_due_reservations():
    now = timezone.now()
    qs = StockReservation.objects.filter(status="active", expires_at__isnull=False, expires_at__lte=now)
    expired = 0
    for reservation in qs.iterator():
        try:
            ReservationService.expire_reservation(reservation=reservation)
            expired += 1
        except Exception:
            continue
    return {"expired": expired}