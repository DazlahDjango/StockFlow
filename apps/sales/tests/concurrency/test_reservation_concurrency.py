# apps/sales/tests/concurrency/test_reservation_concurrency.py

"""
Two concurrent reservations against the same stock must not both succeed
if the combined quantity exceeds available stock.

The current implementation uses select_for_update on StockBalance
(inside inventory's ReservationService), so at most one of two competing
reservations succeeds when stock is tight.
"""

from decimal import Decimal

import pytest

from apps.sales.services.order.order_creation import OrderCreationService
from apps.sales.services.order.order_confirmation import OrderConfirmationService
from apps.sales.services.reservation.reservation_creation import ReservationCreationService


def _make_order(actor, warehouse, product, customer, quantity):
    order = OrderCreationService.create_order(
        actor=actor,
        data={},
        customer_id=customer.pk,
        warehouse_id=warehouse.pk,
        currency="USD",
        lines=[{"sku": product.sku, "product": product.pk, "quantity": quantity, "unit_price": "20.00"}],
    )
    OrderConfirmationService.confirm(actor=actor, order=order, skip_availability=True)
    order.refresh_from_db()
    line = order.lines.active().first()
    return order, line


@pytest.mark.django_db(transaction=True)
def test_two_concurrent_reservations_one_fails_when_stock_tight(tenant, actor, warehouse, product, customer, run_concurrent):
    from apps.inventory.models import StockBalance
    StockBalance.objects.for_tenant(tenant).update(quantity_on_hand=Decimal("10"), quantity_reserved=Decimal("0"))

    order1, line1 = _make_order(actor, warehouse, product, customer, "8")
    order2, line2 = _make_order(actor, warehouse, product, customer, "8")

    from django.db import connection
    connection.close()

    def reserve(order, line):
        return ReservationCreationService.reserve_line(actor=actor, order=order, line=line, quantity="8")

    results, errors = run_concurrent([
        lambda: reserve(order1, line1),
        lambda: reserve(order2, line2),
    ])

    successes = [r for r in results if r is not None and not r.__class__.__name__.endswith("Error")]
    failure_count = sum(1 for e in errors if e is not None)
    assert failure_count >= 1 or len(successes) <= 1

    StockBalance.objects.for_tenant(tenant).update(quantity_reserved=Decimal("0"))


@pytest.mark.django_db(transaction=True)
def test_concurrent_reservations_for_disjoint_stock_both_succeed(tenant, actor, warehouse, product, stock_balance, customer, owner, category, unit_of_measure, run_concurrent):
    from decimal import Decimal
    from apps.catalog.constants import CatalogStatus, ProductLifecycleStage
    from apps.catalog.models import Product
    from apps.inventory.models import StockBalance

    product2 = Product.objects.create(
        tenant=tenant, category=category, unit_of_measure=unit_of_measure,
        sku="CONC-SKU-0002", name="Conc Product 2",
        status=CatalogStatus.ACTIVE, lifecycle_stage=ProductLifecycleStage.ACTIVE,
        is_stock_tracked=True, is_sellable=True, is_purchasable=True,
        created_by=owner, updated_by=owner,
    )
    StockBalance.objects.for_tenant(tenant).create(
        tenant=tenant, product=product2, warehouse=warehouse,
        quantity_on_hand=Decimal("50"), quantity_reserved=Decimal("0"),
    )

    order1, line1 = _make_order(actor, warehouse, product, customer, "5")
    order2, line2 = _make_order(actor, warehouse, product2, customer, "5")

    from django.db import connection
    connection.close()

    results, errors = run_concurrent([
        lambda: ReservationCreationService.reserve_line(actor=actor, order=order1, line=line1, quantity="5"),
        lambda: ReservationCreationService.reserve_line(actor=actor, order=order2, line=line2, quantity="5"),
    ])

    balances = list(
        StockBalance.objects.for_tenant(tenant).values_list(
            "product_id",
            "quantity_on_hand",
            "quantity_reserved",
        )
    )
    assert all(e is None for e in errors), (
        "expected no errors, got: "
        f"{[(type(error).__name__, str(error), getattr(error, 'details', None), repr(error.__cause__)) for error in errors if error is not None]}; "
        f"balances={balances}"
    )
    assert all(r is not None for r in results)