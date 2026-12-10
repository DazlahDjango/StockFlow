import threading

import pytest
from django.db import connection, transaction


pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def test_concurrent_set_default_only_one_wins(tenant, actor, owner_user):
    from apps.warehouse.models import Warehouse, WarehouseSettings
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.constants import WarehouseStatus

    w1 = Warehouse.objects.create(tenant=tenant, code="WH-C1", slug="c1", name="C1", status=WarehouseStatus.ACTIVE, created_by=owner_user, updated_by=owner_user)
    w2 = Warehouse.objects.create(tenant=tenant, code="WH-C2", slug="c2", name="C2", status=WarehouseStatus.ACTIVE, created_by=owner_user, updated_by=owner_user)
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w1, created_by=owner_user, updated_by=owner_user)
    WarehouseSettings.objects.create(tenant=tenant, warehouse=w2, created_by=owner_user, updated_by=owner_user)
    errors = []

    def worker(target):
        try:
            WarehouseLifecycleService.set_default(actor, warehouse=target)
        except Exception as exc:
            errors.append(exc)
        finally:
            connection.close()

    threads = [threading.Thread(target=worker, args=(w,)) for w in (w1, w2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    w1.refresh_from_db()
    w2.refresh_from_db()
    defaults = [w for w in (w1, w2) if w.is_default]
    assert len(defaults) <= 1


def test_concurrent_capacity_reserve_no_overrun(warehouse, capacity):
    from decimal import Decimal
    from apps.warehouse.services.capacity import CapacityEnforcementService

    errors = []

    def worker(amount):
        try:
            CapacityEnforcementService.reserve(warehouse=warehouse, requested=amount)
        except Exception as exc:
            errors.append(exc)
        finally:
            connection.close()

    threads = [threading.Thread(target=worker, args=(Decimal("100"),)) for _ in range(15)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    capacity.refresh_from_db()
    assert capacity.used <= capacity.capacity