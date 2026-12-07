# apps/sales/services/order/order_sequence.py

from django.db import transaction

from apps.sales.constants import (
    SALES_DEFAULT_CUSTOMER_NUMBER_PREFIX,
    SALES_DEFAULT_DISPATCH_NUMBER_PREFIX,
    SALES_DEFAULT_ORDER_NUMBER_PREFIX,
    SALES_DEFAULT_RETURN_NUMBER_PREFIX,
)
from apps.sales.exceptions import SalesSequenceNotFound, ConfigurationInvalid
from apps.sales.models import SalesSequence

__all__ = ["OrderSequenceService"]


_SEQUENCE_DEFAULTS = {
    "order": SALES_DEFAULT_ORDER_NUMBER_PREFIX,
    "return": SALES_DEFAULT_RETURN_NUMBER_PREFIX,
    "dispatch": SALES_DEFAULT_DISPATCH_NUMBER_PREFIX,
    "customer": SALES_DEFAULT_CUSTOMER_NUMBER_PREFIX,
}


class OrderSequenceService:
    @staticmethod
    def _ensure_sequence(tenant, key):
        prefix = _SEQUENCE_DEFAULTS.get(key)
        if prefix is None:
            raise ConfigurationInvalid(f"Unknown sequence key '{key}'.")
        sequence, _ = SalesSequence.all_objects.get_or_create(
            tenant=tenant,
            key=key,
            defaults={"prefix": prefix, "current_value": 0, "padding": 6},
        )
        if sequence.is_deleted:
            sequence.is_deleted = False
            sequence.deleted_at = None
            sequence.deleted_by = None
            sequence.save(update_fields=["is_deleted", "deleted_at", "deleted_by", "updated_at"])
        return sequence

    @staticmethod
    @transaction.atomic
    def next_number(*, tenant, key):
        sequence = OrderSequenceService._ensure_sequence(tenant, key)
        locked = SalesSequence.objects.select_for_update().get(pk=sequence.pk)
        locked.current_value = (locked.current_value or 0) + 1
        locked.save(update_fields=["current_value", "updated_at"])
        formatted = str(locked.current_value).zfill(locked.padding or 6)
        return f"{locked.prefix or ''}{formatted}"

    @staticmethod
    def next_order_number(*, tenant):
        return OrderSequenceService.next_number(tenant=tenant, key="order")

    @staticmethod
    def next_return_number(*, tenant):
        return OrderSequenceService.next_number(tenant=tenant, key="return")

    @staticmethod
    def next_dispatch_number(*, tenant):
        return OrderSequenceService.next_number(tenant=tenant, key="dispatch")

    @staticmethod
    def next_customer_number(*, tenant):
        return OrderSequenceService.next_number(tenant=tenant, key="customer")

    @staticmethod
    @transaction.atomic
    def reset_sequence(*, tenant, key):
        sequence = SalesSequence.objects.select_for_update().filter(tenant=tenant, key=key).first()
        if sequence is None:
            raise SalesSequenceNotFound(f"Sequence '{key}' does not exist.")
        sequence.current_value = 0
        sequence.save(update_fields=["current_value", "updated_at"])
        return sequence

    @staticmethod
    @transaction.atomic
    def peek_number(*, tenant, key):
        sequence = SalesSequence.objects.filter(tenant=tenant, key=key).first()
        if sequence is None:
            return None
        return (sequence.current_value or 0) + 1