import pytest
import threading
from decimal import Decimal
from django.db import connection, connections
from apps.inventory.services.posting import ReceiptService, IssueService
from apps.inventory.services.availability import ReservationService
from apps.inventory.exceptions import InsufficientStockError

@pytest.mark.django_db(transaction=True)
@pytest.mark.concurrency
class TestInventoryConcurrency:
    def test_concurrent_issues_last_unit(self, tenant, product, warehouse, owner_user):
        """
        Two threads attempt to issue the last unit of stock simultaneously.
        One must succeed, the other must fail with InsufficientStockError.
        """
        from apps.inventory.tests.factories import StockBalanceFactory
        from apps.accounts.access.actor import Actor
        from apps.inventory.access.policies import INVENTORY_POLICIES

        StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("1.00"))
        
        # Build standard actor for threads
        actor = Actor(user_id=str(owner_user.pk), tenant_id=str(tenant.pk), membership_id="1", email=owner_user.email, user_type="staff", permission_codes=frozenset(["inventory.stock_movement.post"]))

        errors = []
        
        def issue_stock(key_suffix):
            try:
                IssueService.post_issue(
                    tenant=tenant, product=product, warehouse=warehouse,
                    quantity=Decimal("1.00"), reference_id="SO-CONCURRENT",
                    idempotency_key=f"inventory-idem-concurrent-{key_suffix}",
                    actor=actor
                )
            except InsufficientStockError:
                errors.append("insufficient")
            except Exception as e:
                errors.append(str(e))
            finally:
                connections.close_all()

        t1 = threading.Thread(target=issue_stock, args=("A",))
        t2 = threading.Thread(target=issue_stock, args=("B",))

        t1.start()
        t2.start()
        t1.join()
        t2.join()

        # Exactly one thread should fail with InsufficientStockError
        assert len(errors) == 1
        assert errors[0] == "insufficient"

        # Verify final balance is 0
        from apps.inventory.models import StockBalance
        balance = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse)
        assert balance.quantity_on_hand == Decimal("0.00")

    def test_concurrent_reservations(self, tenant, product, warehouse, owner_user):
        """
        Two threads attempt to reserve stock simultaneously.
        """
        from apps.inventory.tests.factories import StockBalanceFactory
        from apps.accounts.access.actor import Actor
        
        # Only 5 units available
        StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("5.00"))
        actor = Actor(user_id=str(owner_user.pk), tenant_id=str(tenant.pk), membership_id="1", email=owner_user.email, user_type="staff", permission_codes=frozenset())

        errors = []
        
        def reserve_stock(ref_id):
            try:
                ReservationService.create_reservation(
                    tenant=tenant, product=product, warehouse=warehouse,
                    quantity=Decimal("4.00"), reference_type="sales_order",
                    reference_id=ref_id, actor=actor
                )
            except Exception as e:
                errors.append(type(e).__name__)
            finally:
                connections.close_all()

        t1 = threading.Thread(target=reserve_stock, args=("SO-1",))
        t2 = threading.Thread(target=reserve_stock, args=("SO-2",))

        t1.start()
        t2.start()
        t1.join()
        t2.join()

        # One succeeds, one fails with InsufficientAvailableStockError
        assert len(errors) == 1
        assert errors[0] == "InsufficientAvailableStockError"

        from apps.inventory.models import StockBalance
        balance = StockBalance.objects.get(tenant=tenant, product=product, warehouse=warehouse)
        assert balance.quantity_reserved == Decimal("4.00")