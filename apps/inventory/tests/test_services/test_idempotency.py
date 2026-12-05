import pytest
from apps.inventory.services.idempotency import OperationKey
from apps.inventory.exceptions import ReferenceAlreadyClaimedError

@pytest.mark.django_db
def test_operation_key_claim(tenant):
    claim1 = OperationKey.claim(tenant=tenant, idempotency_key="inventory-idempotency-key-1", reference_type="po", reference_id="1")
    assert claim1.created is True
    
    claim2 = OperationKey.claim(tenant=tenant, idempotency_key="inventory-idempotency-key-1", reference_type="po", reference_id="1")
    assert claim2.created is False
    assert claim2.reference.pk == claim1.reference.pk

@pytest.mark.django_db
def test_operation_key_conflict(tenant):
    OperationKey.claim(tenant=tenant, idempotency_key="inventory-idempotency-key-2", reference_type="po", reference_id="1")
    
    with pytest.raises(ReferenceAlreadyClaimedError):
        OperationKey.claim(tenant=tenant, idempotency_key="inventory-idempotency-key-2", reference_type="po", reference_id="2")