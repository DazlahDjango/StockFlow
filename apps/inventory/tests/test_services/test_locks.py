import pytest
from apps.inventory.services.locks import StockLock
from apps.inventory.tests.factories import StockBalanceFactory

@pytest.mark.django_db
def test_lock_balances(tenant, product, warehouse):
    b1 = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse)
    
    locked = StockLock.lock_balances(tenant=tenant, balance_ids=[b1.pk])
    assert len(locked) == 1
    assert locked[0].pk == b1.pk

@pytest.mark.django_db
def test_lock_balance_for_pairs(tenant, product, warehouse, warehouse_b):
    b1 = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse)
    b2 = StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse_b)
    
    pairs = [(product, warehouse), (product, warehouse_b)]
    locked_map = StockLock.lock_balance_for_pairs(tenant=tenant, pairs=pairs)
    
    assert len(locked_map) == 2
    assert (product.pk, warehouse.pk) in locked_map
    assert (product.pk, warehouse_b.pk) in locked_map