from contextlib import contextmanager

from django.db import transaction
from django.db.models import Q

from apps.inventory.exceptions import BalanceNotFoundError
from apps.inventory.models import StockBalance, StockReservation

__all__ = ["StockLock"]


class StockLock:
    @staticmethod
    def balance_key(balance):
        return balance.pk if balance is not None and balance.pk is not None else None

    @staticmethod
    def sort_balances(balances):
        return sorted([b for b in balances if b is not None and b.pk is not None], key=lambda b: b.pk)

    @staticmethod
    def lock_balance(*, tenant, product, warehouse, create=False, defaults=None):
        qs = StockBalance.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, product=product, warehouse=warehouse)
        balance = qs.first()
        if balance is not None:
            return balance
        if not create:
            raise BalanceNotFoundError(details={"product_id": str(getattr(product, "pk", product)), "warehouse_id": str(getattr(warehouse, "pk", warehouse))})
        balance = StockBalance.objects.for_tenant(tenant).create(tenant=tenant, product=product, warehouse=warehouse, **(defaults or {}))
        return StockBalance.objects.for_tenant(tenant).select_for_update().get(pk=balance.pk)

    @staticmethod
    def lock_balance_by_id(*, tenant, balance_id):
        balance = StockBalance.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, pk=balance_id).first()
        if balance is None:
            raise BalanceNotFoundError(details={"balance_id": str(balance_id)})
        return balance

    @staticmethod
    def lock_balances(*, tenant, balance_ids):
        ordered = sorted({str(bid) for bid in balance_ids})
        if not ordered:
            return []
        qs = StockBalance.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, pk__in=ordered).order_by("pk")
        return list(qs)

    @staticmethod
    def lock_balance_for_pairs(*, tenant, pairs):
        if not pairs:
            return {}
        conditions = Q()
        for product, warehouse in pairs:
            conditions |= Q(product=product, warehouse=warehouse)
        qs = StockBalance.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant).filter(conditions).order_by("pk")
        return {(b.product_id, b.warehouse_id): b for b in qs}

    @staticmethod
    def lock_reservation(*, tenant, reservation_id):
        return StockReservation.objects.for_tenant(tenant).select_for_update().filter(tenant=tenant, pk=reservation_id).first()

    @staticmethod
    @contextmanager
    def ordered_lock(*, tenant, balances):
        with transaction.atomic():
            ids = [b.pk for b in balances if b is not None and b.pk is not None]
            locked = StockLock.lock_balances(tenant=tenant, balance_ids=ids)
            yield locked