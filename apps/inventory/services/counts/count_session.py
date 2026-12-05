from django.db import transaction
from django.utils import timezone

from apps.inventory.access.assertions import InventoryAssertions
from apps.inventory.constants import CountStatus
from apps.inventory.exceptions import CountAlreadyPostedError, CountNotFoundError, CountStateError
from apps.inventory.models import StockBalance, StockCount, StockCountLine
from apps.inventory.services.audit.inventory_audit import InventoryAudit

__all__ = ["CountSessionService"]


class CountSessionService:
    @classmethod
    @transaction.atomic
    def open_count(cls, *, tenant, warehouse, products=None, note="", actor=None, metadata=None):
        count = StockCount.objects.for_tenant(tenant).create(tenant=tenant, warehouse=warehouse, status=CountStatus.OPEN, note=note, opened_at=timezone.now(), created_by_id=getattr(actor, "user_id", None))
        balances = StockBalance.objects.for_tenant(tenant).active().for_warehouse(warehouse)
        if products is not None:
            balances = balances.for_products(products)
        for balance in balances.iterator():
            StockCountLine.objects.for_tenant(tenant).create(tenant=tenant, count=count, product=balance.product, book_quantity=balance.quantity_on_hand, counted_quantity=balance.quantity_on_hand, variance=0, created_by_id=getattr(actor, "user_id", None))
        InventoryAudit.record_count(count=count, actor=actor, tenant=tenant, event_code="inventory.count_opened", metadata=metadata)
        return count

    @classmethod
    @transaction.atomic
    def submit_count(cls, *, count, entries, actor=None, metadata=None):
        count = cls._lock_count(count)
        if count.status not in (CountStatus.OPEN,):
            raise CountStateError(details={"status": count.status})
        for entry in entries:
            line = StockCountLine.objects.for_tenant(count.tenant).select_for_update().filter(count=count, product=entry["product"]).first()
            if line is None:
                line = StockCountLine.objects.for_tenant(count.tenant).create(tenant=count.tenant, count=count, product=entry["product"], book_quantity=entry.get("book_quantity", 0), counted_quantity=entry["counted_quantity"], created_by_id=getattr(actor, "user_id", None))
            line.counted_quantity = entry["counted_quantity"]
            line.variance = line.counted_quantity - line.book_quantity
            line.updated_by_id = getattr(actor, "user_id", None)
            line.save(update_fields=["counted_quantity", "variance", "updated_by", "updated_at"])
        count.status = CountStatus.SUBMITTED
        count.updated_by_id = getattr(actor, "user_id", None)
        count.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_count(count=count, actor=actor, tenant=count.tenant, event_code="inventory.count_submitted", metadata=metadata)
        return count

    @classmethod
    @transaction.atomic
    def review_count(cls, *, count, actor=None, metadata=None):
        count = cls._lock_count(count)
        if count.status != CountStatus.SUBMITTED:
            raise CountStateError(details={"status": count.status})
        count.status = CountStatus.REVIEWED
        count.updated_by_id = getattr(actor, "user_id", None)
        count.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_count(count=count, actor=actor, tenant=count.tenant, event_code="inventory.count_reviewed", metadata=metadata)
        return count

    @classmethod
    @transaction.atomic
    def cancel_count(cls, *, count, actor=None, metadata=None):
        count = cls._lock_count(count)
        if count.status == CountStatus.POSTED:
            raise CountAlreadyPostedError(details={"count_id": str(count.pk)})
        if count.status == CountStatus.CANCELLED:
            raise CountStateError(details={"status": count.status})
        count.status = CountStatus.CANCELLED
        count.updated_by_id = getattr(actor, "user_id", None)
        count.save(update_fields=["status", "updated_by", "updated_at"])
        InventoryAudit.record_count(count=count, actor=actor, tenant=count.tenant, event_code="inventory.count_cancelled", metadata=metadata)
        return count

    @staticmethod
    def _lock_count(count):
        locked = StockCount.objects.for_tenant(count.tenant).select_for_update().filter(pk=count.pk).first()
        if locked is None:
            raise CountNotFoundError(details={"count_id": str(count.pk)})
        return locked