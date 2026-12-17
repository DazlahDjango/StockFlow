import pytest
from decimal import Decimal
from rest_framework import status
from apps.inventory.constants import CountStatus, MovementType
from apps.inventory.tests.factories import StockBalanceFactory, StockCountFactory, StockCountLineFactory, StockMovementReasonFactory

@pytest.mark.django_db
def test_list_counts(auth_client, tenant_url, tenant, warehouse):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse)

    response = auth_client.get(f"{tenant_url}counts/")

    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"][0]["id"] == count.pk
    assert response.data["meta"]["total_count"] == 1

@pytest.fixture
def reason(tenant):
    return StockMovementReasonFactory(tenant=tenant, movement_type=MovementType.ADJUSTMENT_OUT, code="COUNT-VAR-OUT")

@pytest.mark.django_db
def test_create_count(auth_client, tenant_url, tenant, warehouse, product):
    data = {
        "warehouse": str(warehouse.pk),
        "products": [str(product.pk)],
        "note": "Q3 Count"
    }
    response = auth_client.post(f"{tenant_url}counts/", data, HTTP_IDEMPOTENCY_KEY="inventory-idem-test-count-create")
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["data"]["status"] == CountStatus.OPEN

@pytest.mark.django_db
def test_submit_count(auth_client, tenant_url, tenant, warehouse, product):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.OPEN)
    StockCountLineFactory(tenant=tenant, count=count, product=product, book_quantity=Decimal("10.00"), counted_quantity=Decimal("10.00"))
    
    data = {"entries": [{"product": str(product.pk), "counted_quantity": "8.00"}]}
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/submit/", data)
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == CountStatus.SUBMITTED

@pytest.mark.django_db
def test_review_count(auth_client, tenant_url, tenant, warehouse):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.SUBMITTED)
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/review/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == CountStatus.REVIEWED

@pytest.mark.django_db
def test_variance_report(auth_client, tenant_url, tenant, warehouse, product):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.REVIEWED)
    StockCountLineFactory(tenant=tenant, count=count, product=product, book_quantity=Decimal("10.00"), counted_quantity=Decimal("8.00"), variance=Decimal("-2.00"))
    
    response = auth_client.get(f"{tenant_url}counts/{count.pk}/variance/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["has_variance"] is True
    assert response.data["data"]["total_negative"] == "-2.0000"

@pytest.mark.django_db
def test_post_count_success(auth_client, tenant_url, tenant, product, warehouse, reason):
    StockBalanceFactory(tenant=tenant, product=product, warehouse=warehouse, quantity_on_hand=Decimal("10.00"))
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.REVIEWED)
    StockCountLineFactory(tenant=tenant, count=count, product=product, book_quantity=Decimal("10.00"), counted_quantity=Decimal("8.00"), variance=Decimal("-2.00"))
    
    data = {"reason": str(reason.pk), "note": "Post variance"}
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/post/", data, HTTP_IDEMPOTENCY_KEY="inventory-idem-test-post-count")
    
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == CountStatus.POSTED
    
    balance = StockBalanceFactory._meta.model.objects.get(tenant=tenant, product=product, warehouse=warehouse)
    assert balance.quantity_on_hand == Decimal("8.00")

@pytest.mark.django_db
def test_post_count_missing_idempotency(auth_client, tenant_url, tenant, warehouse):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.REVIEWED)
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/post/")
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data["error"]["code"] == "idempotency_key_required"

@pytest.mark.django_db
def test_post_count_invalid_state(auth_client, tenant_url, tenant, warehouse):
    # Cannot post a DRAFT/OPEN count
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.OPEN)
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/post/", HTTP_IDEMPOTENCY_KEY="inventory-idem-test-post-invalid")
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data["error"]["code"] == "count_state_invalid"

@pytest.mark.django_db
def test_cancel_count(auth_client, tenant_url, tenant, warehouse):
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.OPEN)
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/cancel/")
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["status"] == CountStatus.CANCELLED

@pytest.mark.django_db
def test_cancel_posted_count(auth_client, tenant_url, tenant, warehouse):
    # Cannot cancel a POSTED count
    count = StockCountFactory(tenant=tenant, warehouse=warehouse, status=CountStatus.POSTED)
    response = auth_client.post(f"{tenant_url}counts/{count.pk}/cancel/")
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.data["error"]["code"] == "count_already_posted"