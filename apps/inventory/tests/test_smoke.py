def test_stock_balance_factory(tenant, product, warehouse):
    from apps.inventory.models import StockBalance
    balance = StockBalance.objects.create(tenant=tenant, product=product, warehouse=warehouse)
    assert balance.pk is not None
    assert balance.quantity_on_hand == 0

def test_stock_movement_factory(tenant, product, warehouse):
    from apps.inventory.tests.factories import StockMovementFactory
    movement = StockMovementFactory(tenant=tenant, product=product, warehouse=warehouse)
    assert movement.pk is not None
    assert movement.idempotency_key.startswith("inventory-idem-key-")

def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    from apps.inventory.models import StockBalance
    assert StockBalance.objects.for_tenant(tenant_a).count() == 0
    assert StockBalance.objects.for_tenant(tenant_b).count() == 0