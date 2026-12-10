# apps/sales/services/order/order_creation.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    ApprovalStatus,
    SalesEventType,
    SalesOrderLineStatus,
    SalesOrderSource,
    SalesOrderStatus,
)
from apps.sales.exceptions import (
    CatalogIntegrationError,
    CustomerBlacklisted,
    CustomerNotActive,
    SalesValidationError,
    WarehouseScopeViolation,
)
from apps.sales.models import Customer, SalesOrder, SalesOrderLine
from apps.sales.services.order.order_sequence import OrderSequenceService
from apps.sales.services.integration.catalog_lookup import CatalogLookupIntegration
from apps.sales.services.sales_audit.sales_audit import SalesAudit
from apps.sales.validators import (
    validate_order_line_count,
    validate_quantity,
    validate_unit_price,
    validate_discount_percent,
    validate_tax_rate,
    validate_currency_code,
)

__all__ = ["OrderCreationService"]


class OrderCreationService:
    @staticmethod
    def _resolve_customer(*, actor, customer_id):
        if customer_id is None:
            return None
        customer = Customer.objects.for_tenant(actor.tenant_id).filter(pk=customer_id).first()
        if customer is None:
            return None
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer.status == "blacklisted":
            raise CustomerBlacklisted("Cannot create an order for a blacklisted customer.")
        if customer.status != "active":
            raise CustomerNotActive("Customer is not active.")
        return customer

    @staticmethod
    def _resolve_warehouse(*, actor, warehouse_id):
        if warehouse_id is None:
            return None
        from apps.warehouse.models import Warehouse
        warehouse = Warehouse.objects.for_tenant(actor.tenant_id).active().filter(pk=warehouse_id).first()
        if warehouse is None:
            return None
        SalesAssertions.assert_warehouse_in_tenant(actor, warehouse)
        try:
            SalesAssertions.assert_warehouse_scope(actor, warehouse)
        except Exception as exc:
            raise WarehouseScopeViolation(str(exc)) from exc
        return warehouse

    @staticmethod
    def _validate_lines(*, actor, raw_lines, order_currency, order_discount_type, max_lines):
        if not raw_lines:
            raise SalesValidationError("At least one order line is required.")
        validate_order_line_count(len(raw_lines), max_lines=max_lines)
        lines_payload = []
        for index, raw in enumerate(raw_lines):
            sku = (raw.get("sku") or "").strip()
            if not sku:
                raise SalesValidationError(f"Line {index + 1}: SKU is required.")
            quantity = validate_quantity(raw.get("quantity"), allow_zero=False)
            unit_price = validate_unit_price(raw.get("unit_price"), allow_zero=True)
            discount_percent = validate_discount_percent(raw.get("discount_percent"), max_percent=getattr(actor, "max_discount_percent", None))
            tax_rate = validate_tax_rate(raw.get("tax_rate"), allow_zero=True)
            if order_discount_type and order_discount_type != "none" and raw.get("discount_percent") is not None:
                SalesAssertions.assert_discount_override_allowed(actor, discount_percent)
            raw_warehouse = raw.get("warehouse")
            warehouse = OrderCreationService._resolve_warehouse(
                actor=actor,
                warehouse_id=getattr(raw_warehouse, "pk", raw_warehouse),
            )
            product_id = getattr(raw.get("product"), "pk", raw.get("product"))
            product_variant_id = getattr(raw.get("product_variant"), "pk", raw.get("product_variant"))
            unit_of_measure_id = getattr(raw.get("unit_of_measure"), "pk", raw.get("unit_of_measure"))
            product = CatalogLookupIntegration.resolve_product(
                tenant_id=actor.tenant_id,
                product_id=product_id,
            )
            if product_id is not None and product is None:
                raise CatalogIntegrationError("Product not found.", details={"product_id": str(product_id)})
            product_variant = CatalogLookupIntegration.resolve_variant(
                tenant_id=actor.tenant_id,
                variant_id=product_variant_id,
            )
            if product_variant_id is not None and (
                product_variant is None
                or product is None
                or product_variant.product_id != product.pk
            ):
                raise CatalogIntegrationError(
                    "Product variant does not belong to the selected product.",
                    details={"product_variant_id": str(product_variant_id)},
                )
            unit_of_measure = CatalogLookupIntegration.resolve_uom(
                tenant_id=actor.tenant_id,
                uom_id=unit_of_measure_id,
            )
            if unit_of_measure_id is not None and unit_of_measure is None:
                raise CatalogIntegrationError(
                    "Unit of measure not found.",
                    details={"unit_of_measure_id": str(unit_of_measure_id)},
                )
            subtotal = (quantity * unit_price).quantize(Decimal("0.01"))
            discount_amount = (subtotal * (discount_percent / Decimal("100"))).quantize(Decimal("0.01")) if discount_percent else Decimal("0.00")
            taxable = subtotal - discount_amount
            tax_amount = (taxable * (tax_rate / Decimal("100"))).quantize(Decimal("0.01")) if tax_rate else Decimal("0.00")
            total_amount = taxable + tax_amount
            lines_payload.append({
                "position": index,
                "sku": sku,
                "product": product,
                "product_variant": product_variant,
                "product_name": raw.get("product_name", ""),
                "unit_of_measure": unit_of_measure,
                "warehouse": warehouse,
                "quantity_ordered": quantity,
                "unit_price": unit_price,
                "discount_type": raw.get("discount_type") or "none",
                "discount_percent": discount_percent,
                "discount_amount": discount_amount,
                "tax_rate": tax_rate,
                "tax_amount": tax_amount,
                "subtotal": subtotal,
                "total_amount": total_amount,
                "unit_cost": raw.get("unit_cost") or Decimal("0"),
                "notes": raw.get("notes", ""),
                "metadata": raw.get("metadata") or {},
                "status": SalesOrderLineStatus.PENDING,
            })
        return lines_payload

    @staticmethod
    def _compute_totals(*, lines_payload, order_discount_percent, order_discount_amount, shipping_amount):
        subtotal = sum((line["subtotal"] for line in lines_payload), Decimal("0.00"))
        tax_total = sum((line["tax_amount"] for line in lines_payload), Decimal("0.00"))
        discount_total = sum((line["discount_amount"] for line in lines_payload), Decimal("0.00"))
        if order_discount_amount:
            discount_total += order_discount_amount
        elif order_discount_percent:
            discount_total += (subtotal * (order_discount_percent / Decimal("100"))).quantize(Decimal("0.01"))
        total_amount = (subtotal - discount_total) + tax_total + (shipping_amount or Decimal("0.00"))
        total_ordered_quantity = sum((line["quantity_ordered"] for line in lines_payload), Decimal("0"))
        return {
            "subtotal": subtotal,
            "discount_amount": discount_total,
            "tax_amount": tax_total,
            "shipping_amount": shipping_amount or Decimal("0.00"),
            "total_amount": total_amount,
            "balance_due": total_amount,
            "total_ordered_quantity": total_ordered_quantity,
        }

    @staticmethod
    @transaction.atomic
    def create_order(
        *,
        actor,
        data,
        request=None,
        customer_id=None,
        warehouse_id=None,
        external_reference=None,
        currency=None,
        priority=None,
        source=None,
        payment_terms=None,
        shipping_method=None,
        tax_mode=None,
        discount_type=None,
        discount_percent=None,
        discount_amount=None,
        shipping_amount=None,
        expected_dispatch_at=None,
        expires_at=None,
        shipping_address=None,
        billing_address=None,
        contact_info=None,
        notes=None,
        internal_notes=None,
        tags=None,
        metadata=None,
        lines=None,
        idempotency_key=None,
    ):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CREATE)
        order_currency = (currency or "USD").upper()
        validate_currency_code(order_currency)
        if idempotency_key:
            existing = SalesOrder.objects.for_tenant(actor.tenant_id).filter(idempotency_key=idempotency_key).first()
            if existing is not None:
                return existing

        customer = OrderCreationService._resolve_customer(actor=actor, customer_id=customer_id)
        warehouse = OrderCreationService._resolve_warehouse(actor=actor, warehouse_id=warehouse_id)

        validate_discount_percent(discount_percent, max_percent=getattr(actor, "max_discount_percent", None))
        validated_lines = OrderCreationService._validate_lines(
            actor=actor,
            raw_lines=lines or [],
            order_currency=order_currency,
            order_discount_type=discount_type,
            max_lines=getattr(actor, "sales_policy_snapshot", {}).get("max_order_lines") or None,
        )
        totals = OrderCreationService._compute_totals(
            lines_payload=validated_lines,
            order_discount_percent=discount_percent,
            order_discount_amount=discount_amount,
            shipping_amount=shipping_amount,
        )

        order_number = OrderSequenceService.next_order_number(tenant=actor.tenant_id)
        order = SalesOrder.objects.create(
            tenant_id=actor.tenant_id,
            order_number=order_number,
            external_reference=external_reference or "",
            customer=customer,
            customer_name=(customer.name if customer else (data.get("customer_name") or "")),
            customer_email=(customer.email if customer else (data.get("customer_email") or "")),
            customer_phone=(customer.phone if customer else (data.get("customer_phone") or "")),
            warehouse=warehouse,
            status=SalesOrderStatus.DRAFT,
            priority=priority or "normal",
            source=source or SalesOrderSource.MANUAL,
            approval_status=ApprovalStatus.NOT_REQUIRED,
            payment_terms=payment_terms or "net_30",
            shipping_method=shipping_method or "standard",
            tax_mode=tax_mode or "exclusive",
            discount_type=discount_type or "none",
            currency=order_currency,
            subtotal=totals["subtotal"],
            discount_amount=totals["discount_amount"],
            discount_percent=discount_percent or Decimal("0"),
            tax_amount=totals["tax_amount"],
            shipping_amount=totals["shipping_amount"],
            total_amount=totals["total_amount"],
            balance_due=totals["balance_due"],
            total_ordered_quantity=totals["total_ordered_quantity"],
            expected_dispatch_at=expected_dispatch_at,
            expires_at=expires_at,
            shipping_address=shipping_address or {},
            billing_address=billing_address or {},
            contact_info=contact_info or {},
            notes=notes or "",
            internal_notes=internal_notes or "",
            tags=tags or [],
            metadata=metadata or {},
            idempotency_key=idempotency_key or "",
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )

        created_lines = []
        for payload in validated_lines:
            created_lines.append(SalesOrderLine.objects.create(
                tenant_id=actor.tenant_id,
                order=order,
                created_by_id=actor.user_id,
                updated_by_id=actor.user_id,
                **payload,
            ))

        SalesAudit.record_order(order=order, actor=actor.user_id, event_code=SalesEventType.ORDER_CREATED, request=request)
        for line in created_lines:
            SalesAudit.record_order_line(line=line, actor=actor.user_id, event_code=SalesEventType.ORDER_CREATED, request=request)

        return order

    @staticmethod
    @transaction.atomic
    def create_from_quotation(*, actor, quotation_order, request=None, **overrides):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CREATE)
        SalesAssertions.assert_order_in_tenant(actor, quotation_order)
        SalesAssertions.assert_order_mutable(quotation_order)
        quotation_lines = quotation_order.lines.active().ordered_by_position()
        payload_lines = []
        for line in quotation_lines:
            payload_lines.append({
                "sku": line.sku,
                "product": line.product_id,
                "product_variant": line.product_variant_id if line.product_variant else None,
                "product_name": line.product_name,
                "unit_of_measure": line.unit_of_measure_id if line.unit_of_measure else None,
                "warehouse": line.warehouse_id if line.warehouse else None,
                "quantity": line.quantity_ordered,
                "unit_price": line.unit_price,
                "discount_type": line.discount_type,
                "discount_percent": line.discount_percent,
                "tax_rate": line.tax_rate,
                "unit_cost": line.unit_cost,
                "notes": line.notes,
                "metadata": line.metadata,
            })
        return OrderCreationService.create_order(
            actor=actor,
            data={"customer_name": quotation_order.customer_name},
            request=request,
            customer_id=quotation_order.customer_id,
            warehouse_id=quotation_order.warehouse_id,
            external_reference=quotation_order.external_reference,
            currency=quotation_order.currency,
            priority=quotation_order.priority,
            source=SalesOrderSource.QUOTATION,
            payment_terms=quotation_order.payment_terms,
            shipping_method=quotation_order.shipping_method,
            tax_mode=quotation_order.tax_mode,
            discount_type=quotation_order.discount_type,
            discount_percent=quotation_order.discount_percent,
            discount_amount=quotation_order.discount_amount,
            shipping_amount=quotation_order.shipping_amount,
            shipping_address=quotation_order.shipping_address,
            billing_address=quotation_order.billing_address,
            contact_info=quotation_order.contact_info,
            notes=quotation_order.notes,
            internal_notes=quotation_order.internal_notes,
            tags=quotation_order.tags,
            metadata=quotation_order.metadata,
            lines=payload_lines,
        )

    @staticmethod
    @transaction.atomic
    def create_repeat(*, actor, source_order, request=None, **overrides):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_CREATE)
        SalesAssertions.assert_order_in_tenant(actor, source_order)
        payload_lines = []
        for line in source_order.lines.active().ordered_by_position():
            payload_lines.append({
                "sku": line.sku,
                "product": line.product_id,
                "product_variant": line.product_variant_id if line.product_variant else None,
                "product_name": line.product_name,
                "unit_of_measure": line.unit_of_measure_id if line.unit_of_measure else None,
                "warehouse": line.warehouse_id if line.warehouse else None,
                "quantity": line.quantity_ordered,
                "unit_price": line.unit_price,
                "discount_type": line.discount_type,
                "discount_percent": line.discount_percent,
                "tax_rate": line.tax_rate,
                "unit_cost": line.unit_cost,
                "notes": line.notes,
                "metadata": line.metadata,
            })
        return OrderCreationService.create_order(
            actor=actor,
            data={},
            request=request,
            customer_id=source_order.customer_id,
            warehouse_id=source_order.warehouse_id,
            currency=source_order.currency,
            priority=source_order.priority,
            source=SalesOrderSource.REPEAT,
            payment_terms=source_order.payment_terms,
            shipping_method=source_order.shipping_method,
            tax_mode=source_order.tax_mode,
            discount_type=source_order.discount_type,
            discount_percent=source_order.discount_percent,
            discount_amount=source_order.discount_amount,
            shipping_amount=source_order.shipping_amount,
            shipping_address=source_order.shipping_address,
            billing_address=source_order.billing_address,
            contact_info=source_order.contact_info,
            notes=source_order.notes,
            internal_notes=source_order.internal_notes,
            tags=source_order.tags,
            metadata=source_order.metadata,
            lines=payload_lines,
        )