# apps/sales/services/order/order_line_management.py

from decimal import Decimal

from django.db import transaction

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    SALES_DEFAULT_MAX_ORDER_LINES,
    SalesOrderLineStatus,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    OrderLineNotFound,
    SalesValidationError,
)
from apps.sales.models import SalesOrderLine
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import (
    validate_discount_percent,
    validate_order_line_count,
    validate_quantity,
    validate_tax_rate,
    validate_unit_price,
)

__all__ = ["OrderLineManagementService"]


class OrderLineManagementService:
    @staticmethod
    def _recompute_order_totals(order):
        active_lines = order.lines.active()
        subtotal = Decimal("0.00")
        tax_total = Decimal("0.00")
        discount_total = Decimal("0.00")
        total_quantity = Decimal("0")
        for line in active_lines:
            subtotal += line.subtotal or Decimal("0.00")
            tax_total += line.tax_amount or Decimal("0.00")
            discount_total += line.discount_amount or Decimal("0.00")
            total_quantity += line.quantity_ordered or Decimal("0")
        if order.discount_type == "percentage" and order.discount_percent:
            discount_total += (subtotal * (order.discount_percent / Decimal("100"))).quantize(Decimal("0.01"))
        elif order.discount_type == "fixed_amount" and order.discount_amount:
            discount_total += order.discount_amount
        total_amount = (subtotal - discount_total) + tax_total + (order.shipping_amount or Decimal("0.00"))
        order.subtotal = subtotal
        order.discount_amount = discount_total
        order.tax_amount = tax_total
        order.total_amount = total_amount
        order.balance_due = total_amount
        order.total_ordered_quantity = total_quantity
        order.save(update_fields=["subtotal", "discount_amount", "tax_amount", "total_amount", "balance_due", "total_ordered_quantity", "updated_at"])
        return order

    @staticmethod
    def _ensure_mutable(order):
        if order.status not in {SalesOrderStatus.DRAFT, SalesOrderStatus.ON_HOLD}:
            SalesAssertions.assert_order_mutable(order)

    @staticmethod
    @transaction.atomic
    def add_line(*, actor, order, payload, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_EDIT)
        SalesAssertions.assert_order_in_tenant(actor, order)
        OrderLineManagementService._ensure_mutable(order)
        existing_count = order.lines.active().count()
        limit = getattr(actor, "sales_policy_snapshot", {}).get("max_order_lines") or SALES_DEFAULT_MAX_ORDER_LINES
        validate_order_line_count(existing_count + 1, max_lines=limit)

        sku = (payload.get("sku") or "").strip()
        if not sku:
            raise SalesValidationError("SKU is required.")
        quantity = validate_quantity(payload.get("quantity"), allow_zero=False)
        unit_price = validate_unit_price(payload.get("unit_price"), allow_zero=True)
        discount_percent = validate_discount_percent(payload.get("discount_percent"), max_percent=getattr(actor, "max_discount_percent", None))
        tax_rate = validate_tax_rate(payload.get("tax_rate"), allow_zero=True)
        if discount_percent:
            SalesAssertions.assert_discount_override_allowed(actor, discount_percent)
        subtotal = (quantity * unit_price).quantize(Decimal("0.01"))
        discount_amount = (subtotal * (discount_percent / Decimal("100"))).quantize(Decimal("0.01")) if discount_percent else Decimal("0.00")
        taxable = subtotal - discount_amount
        tax_amount = (taxable * (tax_rate / Decimal("100"))).quantize(Decimal("0.01")) if tax_rate else Decimal("0.00")
        total_amount = taxable + tax_amount

        position = existing_count
        line = SalesOrderLine.objects.create(
            tenant_id=actor.tenant_id,
            order=order,
            position=position,
            sku=sku,
            product_id=payload.get("product"),
            product_variant_id=payload.get("product_variant"),
            product_name=payload.get("product_name") or "",
            unit_of_measure_id=payload.get("unit_of_measure"),
            warehouse_id=payload.get("warehouse"),
            status=SalesOrderLineStatus.PENDING,
            quantity_ordered=quantity,
            unit_price=unit_price,
            discount_type=payload.get("discount_type") or "none",
            discount_percent=discount_percent,
            discount_amount=discount_amount,
            tax_rate=tax_rate,
            tax_amount=tax_amount,
            subtotal=subtotal,
            total_amount=total_amount,
            unit_cost=payload.get("unit_cost") or Decimal("0"),
            notes=payload.get("notes") or "",
            metadata=payload.get("metadata") or {},
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        OrderLineManagementService._recompute_order_totals(order)
        SalesAudit.record_order_line(line=line, actor=actor.user_id, event_code="sales.order_updated", request=request)
        return line

    @staticmethod
    @transaction.atomic
    def update_line(*, actor, line, payload, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_EDIT)
        SalesAssertions.assert_order_line_in_tenant(actor, line)
        order = line.order
        SalesAssertions.assert_order_in_tenant(actor, order)
        OrderLineManagementService._ensure_mutable(order)
        if line.status not in {SalesOrderLineStatus.PENDING, SalesOrderLineStatus.BACKORDERED}:
            raise SalesValidationError("Only pending or backordered lines may be updated.")

        before = {field.name: getattr(line, field.name) for field in line._meta.concrete_fields}

        if "quantity" in payload:
            line.quantity_ordered = validate_quantity(payload.get("quantity"), allow_zero=False)
        if "unit_price" in payload:
            new_price = validate_unit_price(payload.get("unit_price"), allow_zero=True)
            if new_price != line.unit_price:
                SalesAssertions.assert_price_override_allowed(actor)
            line.unit_price = new_price
        if "discount_percent" in payload:
            new_discount = validate_discount_percent(payload.get("discount_percent"), max_percent=getattr(actor, "max_discount_percent", None))
            if new_discount != line.discount_percent:
                SalesAssertions.assert_discount_override_allowed(actor, new_discount)
            line.discount_percent = new_discount
        if "discount_type" in payload:
            line.discount_type = payload.get("discount_type") or "none"
        if "tax_rate" in payload:
            line.tax_rate = validate_tax_rate(payload.get("tax_rate"), allow_zero=True)
        if "notes" in payload:
            line.notes = payload.get("notes") or ""
        if "metadata" in payload:
            line.metadata = payload.get("metadata") or {}

        subtotal = (line.quantity_ordered * line.unit_price).quantize(Decimal("0.01"))
        discount_amount = (subtotal * (line.discount_percent / Decimal("100"))).quantize(Decimal("0.01")) if line.discount_percent else Decimal("0.00")
        taxable = subtotal - discount_amount
        tax_amount = (taxable * (line.tax_rate / Decimal("100"))).quantize(Decimal("0.01")) if line.tax_rate else Decimal("0.00")
        total_amount = taxable + tax_amount
        line.subtotal = subtotal
        line.discount_amount = discount_amount
        line.tax_amount = tax_amount
        line.total_amount = total_amount
        line.updated_by_id = actor.user_id
        line.save()

        OrderLineManagementService._recompute_order_totals(order)
        SalesAudit.record_order_line(line=line, actor=actor.user_id, event_code="sales.order_updated", before=before, request=request)
        return line

    @staticmethod
    @transaction.atomic
    def remove_line(*, actor, line, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_EDIT)
        SalesAssertions.assert_order_line_in_tenant(actor, line)
        order = line.order
        SalesAssertions.assert_order_in_tenant(actor, order)
        OrderLineManagementService._ensure_mutable(order)
        if line.status not in {SalesOrderLineStatus.PENDING, SalesOrderLineStatus.BACKORDERED}:
            raise SalesValidationError("Only pending or backordered lines may be removed.")
        remaining = order.lines.active().exclude(pk=line.pk).count()
        if remaining == 0:
            raise SalesValidationError("An order must retain at least one line.")
        line.soft_delete(by=actor.user_id)
        OrderLineManagementService._recompute_order_totals(order)
        SalesAudit.record_order_line(line=line, actor=actor.user_id, event_code="sales.order_updated", request=request)
        return line

    @staticmethod
    @transaction.atomic
    def reorder_lines(*, actor, order, ordered_ids, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_EDIT)
        SalesAssertions.assert_order_in_tenant(actor, order)
        OrderLineManagementService._ensure_mutable(order)
        lines = list(order.lines.active().ordered_by_position())
        index_map = {str(line.pk): line for line in lines}
        ordered_ids = [str(x) for x in ordered_ids]
        if set(ordered_ids) != set(index_map.keys()):
            raise SalesValidationError("Reorder payload must include every active line exactly once.")
        for position, line_id in enumerate(ordered_ids):
            line = index_map[line_id]
            line.position = position
            line.updated_by_id = actor.user_id
            line.save(update_fields=["position", "updated_by_id", "updated_at"])
        SalesAudit.record_order(order=order, actor=actor.user_id, event_code="sales.order_updated", request=request)
        return order