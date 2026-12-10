# apps/sales/services/reservation/reservation_creation.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.inventory.constants import ReferenceType as InventoryReferenceType
from apps.inventory.services.availability import ReservationService as InventoryReservationService
from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ReservationStatus,
    SalesEventType,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    InsufficientAvailability,
    InsufficientReservation,
    InventoryIntegrationError,
    OrderNotReservable,
    SalesValidationError,
)
from apps.sales.models import Reservation
from apps.sales.services.availability.availability_checker import AvailabilityChecker
from apps.sales.services.reservation.reservation_policy import ReservationPolicyService
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import validate_quantity

__all__ = ["ReservationCreationService"]


class ReservationCreationService:
    @staticmethod
    def _resolve_product_and_warehouse(*, line, order):
        if line.product_id is None:
            raise SalesValidationError("Order line has no product to reserve.")
        from apps.catalog.models import Product
        from apps.warehouse.models import Warehouse
        product = Product.objects.for_tenant(order.tenant_id).filter(pk=line.product_id).first()
        if product is None:
            raise SalesValidationError("Product not found for reservation.")
        warehouse_id = line.warehouse_id or order.warehouse_id
        if warehouse_id is None:
            raise SalesValidationError("Reservation requires a warehouse.")
        warehouse = Warehouse.objects.for_tenant(order.tenant_id).filter(pk=warehouse_id).first()
        if warehouse is None:
            raise SalesValidationError("Warehouse not found for reservation.")
        return product, warehouse

    @staticmethod
    @transaction.atomic
    def reserve_line(*, actor, order, line, quantity=None, request=None, expires_at=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_CREATE)
        SalesAssertions.assert_order_in_tenant(actor, order)
        SalesAssertions.assert_order_line_in_tenant(actor, line)
        SalesAssertions.assert_order_line_matches_order(line, order)
        if order.status not in {SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED, SalesOrderStatus.RESERVED}:
            raise OrderNotReservable("Order is not in a reservable state.")
        remaining = (line.quantity_ordered or Decimal("0")) - (line.quantity_reserved or Decimal("0"))
        requested = Decimal(str(quantity)) if quantity is not None else remaining
        if requested <= 0:
            raise SalesValidationError("Reservation quantity must be positive.")
        if requested > remaining:
            raise InsufficientReservation("Requested quantity exceeds the remaining order quantity.")
        validate_quantity(requested, allow_zero=False)

        product, warehouse = ReservationCreationService._resolve_product_and_warehouse(line=line, order=order)

        if expires_at is None:
            expires_at = ReservationPolicyService.compute_expiry(actor, base_datetime=timezone.now())

        reservation = Reservation.objects.create(
            tenant_id=actor.tenant_id,
            order=order,
            line=line,
            product=product,
            product_variant=line.product_variant,
            warehouse=warehouse,
            status=ReservationStatus.ACTIVE,
            quantity_reserved=requested,
            quantity_consumed=Decimal("0"),
            quantity_released=Decimal("0"),
            expires_at=expires_at,
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )

        try:
            inventory_reservation = InventoryReservationService.create_reservation(
                tenant=order.tenant,
                product=product,
                warehouse=warehouse,
                quantity=requested,
                reference_type=InventoryReferenceType.SALES_ORDER,
                reference_id=str(reservation.pk),
                expires_at=expires_at,
                actor=actor,
                metadata={"sales_order_id": str(order.pk), "sales_order_line_id": str(line.pk), "sales_reservation_id": str(reservation.pk)},
            )
        except Exception as exc:
            reservation.delete()
            raise InventoryIntegrationError("Failed to create the inventory reservation.", details={"reason": str(exc)}) from exc

        reservation.stock_reservation = inventory_reservation
        reservation.updated_by_id = actor.user_id
        reservation.save(update_fields=["stock_reservation", "updated_by", "updated_at"])

        line.quantity_reserved = (line.quantity_reserved or Decimal("0")) + requested
        line.status = "reserved" if line.quantity_reserved >= line.quantity_ordered else "partially_reserved"
        line.updated_by_id = actor.user_id
        line.save(update_fields=["quantity_reserved", "status", "updated_by", "updated_at"])
        statuses = list(order.lines.active().values_list("status", flat=True))
        if statuses and all(status == "reserved" for status in statuses):
            order.status = SalesOrderStatus.RESERVED
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "updated_by", "updated_at"])
        elif any(status in {"reserved", "partially_reserved"} for status in statuses):
            order.status = SalesOrderStatus.PARTIALLY_RESERVED
            order.updated_by_id = actor.user_id
            order.save(update_fields=["status", "updated_by", "updated_at"])

        SalesAudit.record_reservation(reservation=reservation, actor=actor.user_id, event_code=SalesEventType.RESERVATION_CREATED, request=request)
        return reservation

    @staticmethod
    @transaction.atomic
    def reserve_order(*, actor, order, request=None, expires_at=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RESERVATION_CREATE)
        SalesAssertions.assert_order_in_tenant(actor, order)
        if order is None:
            raise OrderNotReservable("Order is required.")
        if order.status not in {SalesOrderStatus.CONFIRMED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED}:
            raise OrderNotReservable("Order is not in a reservable state.")

        checker = AvailabilityChecker(actor=actor)
        from apps.sales.services.availability.availability_policy import AvailabilityPolicyService
        allow_backorder = AvailabilityPolicyService.allow_backorder(actor)

        created = []
        for line in order.lines.active().requiring_reservation().ordered_by_position():
            result = checker.check_line(line)
            if not result["available"] and not allow_backorder:
                raise InsufficientAvailability(
                    "Insufficient availability to reserve the order.",
                    details={"line_id": str(line.pk), "requested": str(result["requested"]), "available": str(result["available_quantity"]), "shortfall": str(result["shortfall"])},
                )
            if result["available_quantity"] <= 0 and allow_backorder:
                continue
            reservation = ReservationCreationService.reserve_line(actor=actor, order=order, line=line, request=request, expires_at=expires_at)
            created.append(reservation)

        total_active = order.lines.active().count()
        reserved_count = order.lines.active().filter(status="reserved").count()
        partial_count = order.lines.active().filter(status="partially_reserved").count()

        if total_active > 0 and reserved_count == total_active:
            order.status = SalesOrderStatus.RESERVED
        elif reserved_count > 0 or partial_count > 0:
            order.status = SalesOrderStatus.PARTIALLY_RESERVED
        order.updated_by_id = actor.user_id
        order.save(update_fields=["status", "updated_by", "updated_at"])
        return created

    @staticmethod
    @transaction.atomic
    def reserve_on_policy(*, actor, order, request=None):
        policy = ReservationPolicyService.get_policy_for_order(actor, order)
        if policy in {"none", "manual"}:
            return []
        if policy in {"on_creation", "on_confirm", "on_approval"}:
            return ReservationCreationService.reserve_order(actor=actor, order=order, request=request)
        return []