import pytest
from rest_framework import status
from decimal import Decimal

@pytest.mark.django_db
class TestInventoryWorkflows:
    def test_full_purchase_to_dispatch_workflow(self, auth_client, tenant, warehouse, warehouse_b, product):
        """
        Simulates a full end-to-end flow:
        1. Receive goods (Purchase Order)
        2. Check availability
        3. Transfer goods to another warehouse
        4. Adjust stock (write-off)
        5. Stock count (variance)
        6. Reconcile
        """
        from apps.inventory.constants import MovementType, ReferenceType, TransferStatus, AdjustmentStatus, CountStatus
        from apps.inventory.tests.factories import StockMovementReasonFactory
        from apps.inventory.models import StockBalance

        # 1. Receive 100 units into Main Warehouse
        receipt_data = {
            "product": str(product.pk),
            "warehouse": str(warehouse.pk),
            "movement_type": MovementType.RECEIPT,
            "quantity": "100.00",
            "reference_type": ReferenceType.PURCHASE_ORDER,
            "reference_id": "PO-999"
        }
        res = auth_client.post(f"/api/t/{tenant.slug}/inventory/movements/", receipt_data, HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-1")
        assert res.status_code == status.HTTP_201_CREATED
        assert res.data["data"]["balance"]["quantity_on_hand"] == "100.0000"

        # 2. Check Availability
        res_avail = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
        assert res_avail.data["data"]["available"] == "100.0000"

        # 3. Transfer 40 units to Secondary Warehouse
        transfer_data = {
            "source_warehouse": str(warehouse.pk),
            "destination_warehouse": str(warehouse_b.pk),
            "lines": [{"product": str(product.pk), "quantity": "40.00"}]
        }
        res_tx = auth_client.post(f"/api/t/{tenant.slug}/inventory/transfers/", transfer_data, HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-tx-create")
        tx_id = res_tx.data["data"]["id"]

        # Approve and Complete
        auth_client.post(f"/api/t/{tenant.slug}/inventory/transfers/{tx_id}/approve/")
        res_tx_complete = auth_client.post(f"/api/t/{tenant.slug}/inventory/transfers/{tx_id}/complete/", HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-tx-complete")
        assert res_tx_complete.status_code == status.HTTP_200_OK

        # Verify Balances
        res_avail = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
        assert res_avail.data["data"]["available"] == "60.0000"
        
        res_avail_b = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse_b.pk}")
        assert res_avail_b.data["data"]["available"] == "40.0000"

        # 4. Adjust stock (write-off 5 units from Main Warehouse)
        reason = StockMovementReasonFactory(tenant=tenant, movement_type=MovementType.ADJUSTMENT_OUT, code="DMG")
        adj_data = {
            "warehouse": str(warehouse.pk),
            "reason": str(reason.pk),
            "lines": [{"product": str(product.pk), "quantity": "-5.00", "book_quantity": "60.00"}]
        }
        res_adj = auth_client.post(f"/api/t/{tenant.slug}/inventory/adjustments/", adj_data, HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-adj-create")
        adj_id = res_adj.data["data"]["id"]
        
        auth_client.post(f"/api/t/{tenant.slug}/inventory/adjustments/{adj_id}/approve/")
        auth_client.post(f"/api/t/{tenant.slug}/inventory/adjustments/{adj_id}/post/", HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-adj-post")

        res_avail = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
        assert res_avail.data["data"]["available"] == "55.0000"

        # 5. Stock Count (count 50, variance -5)
        count_data = {
            "warehouse": str(warehouse.pk),
            "products": [str(product.pk)],
            "note": "Q3 Count"
        }
        res_count = auth_client.post(f"/api/t/{tenant.slug}/inventory/counts/", count_data, HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-count-create")
        count_id = res_count.data["data"]["id"]
        
        # Submit actual count (50)
        submit_data = {"entries": [{"product": str(product.pk), "counted_quantity": "50.00"}]}
        auth_client.post(f"/api/t/{tenant.slug}/inventory/counts/{count_id}/submit/", submit_data)
        auth_client.post(f"/api/t/{tenant.slug}/inventory/counts/{count_id}/review/")
        auth_client.post(f"/api/t/{tenant.slug}/inventory/counts/{count_id}/post/", HTTP_IDEMPOTENCY_KEY="inventory-idem-flow-count-post")

        res_avail = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
        assert res_avail.data["data"]["available"] == "50.0000"

        # 6. Reconcile (should be clean)
        from apps.inventory.services.reconciliation import ReconciliationService

        report = ReconciliationService.run(tenant=tenant)
        assert report.violations == []
        assert report.total_balances == 2

    def test_idempotent_movement_replay(self, auth_client, tenant, warehouse, product):
        """Verify that sending the same Idempotency-Key twice does not double-post."""
        from apps.inventory.constants import MovementType, ReferenceType

        data = {
            "product": str(product.pk),
            "warehouse": str(warehouse.pk),
            "movement_type": MovementType.RECEIPT,
            "quantity": "10.00",
            "reference_type": ReferenceType.PURCHASE_ORDER,
            "reference_id": "PO-IDEM"
        }

        # First Call
        res1 = auth_client.post(f"/api/t/{tenant.slug}/inventory/movements/", data, HTTP_IDEMPOTENCY_KEY="inventory-idem-replay-1")
        assert res1.status_code == status.HTTP_201_CREATED
        
        # Second Call
        res2 = auth_client.post(f"/api/t/{tenant.slug}/inventory/movements/", data, HTTP_IDEMPOTENCY_KEY="inventory-idem-replay-1")
        
        # Check Availability
        res_avail = auth_client.get(f"/api/t/{tenant.slug}/inventory/balances/availability/?product={product.pk}&warehouse={warehouse.pk}")
        
        # Assert 201 on both, but balance only increased by 10, not 20
        assert res2.status_code == status.HTTP_201_CREATED
        assert res_avail.data["data"]["on_hand"] == "10.0000"