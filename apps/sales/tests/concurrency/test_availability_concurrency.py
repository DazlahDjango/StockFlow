# apps/sales/tests/concurrency/test_availability_concurrency.py

"""
Concurrent availability checks are read-only and must be consistent under load.
The test asserts the reads reflect a stable snapshot per transaction — i.e.,
running N availability checks in parallel doesn't return N inconsistent answers.
"""

from decimal import Decimal

import pytest

from apps.sales.services.availability.availability_query import AvailabilityQueryService


@pytest.mark.django_db(transaction=True)
def test_concurrent_availability_reads_consistent(tenant, actor, warehouse, product, stock_balance, run_concurrent):
    from django.db import connection
    connection.close()

    def check():
        return AvailabilityQueryService.get_product_availability(actor=actor, product_id=product.pk, warehouse_id=warehouse.pk)

    results, errors = run_concurrent([check for _ in range(5)])
    assert all(e is None for e in errors), f"unexpected errors: {errors}"
    quantities = {r["available_quantity"] for r in results}
    assert quantities == {Decimal("100")}