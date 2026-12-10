import pytest


pytestmark = pytest.mark.django_db


def test_list_capacities(api_client_for, owner_user, capacity, capacity_url):
    client = api_client_for(owner_user)
    response = client.get(capacity_url)
    assert response.status_code == 200
    assert response.json()["meta"]["count"] == 1


def test_create_capacity(api_client_for, owner_user, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(capacity_url, {"capacity": "500"}, format="json")
    assert response.status_code == 201
    body = response.json()["data"]
    assert body["capacity"] == "500.0000"
    assert body["used"] == "0.0000"


def test_create_capacity_with_custom_unit_missing_label_returns_400(api_client_for, owner_user, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(capacity_url, {"capacity": "500", "unit": "custom"}, format="json")
    assert response.status_code == 400


def test_update_limit(api_client_for, owner_user, capacity, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/update-limit/", {"capacity": "1500"}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["capacity"] == "1500.0000"


def test_update_limit_below_used_returns_400(api_client_for, owner_user, capacity, capacity_url):
    from decimal import Decimal
    capacity.used = Decimal("800")
    capacity.save(update_fields=["used"])
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/update-limit/", {"capacity": "100"}, format="json")
    assert response.status_code == 400


def test_reserve_capacity(api_client_for, owner_user, capacity, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/reserve/", {"requested": "100"}, format="json")
    assert response.status_code == 204
    capacity.refresh_from_db()
    assert capacity.used == 100


def test_reserve_capacity_exceeded_returns_409(api_client_for, owner_user, capacity, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/reserve/", {"requested": "2000"}, format="json")
    assert response.status_code == 409


def test_release_capacity(api_client_for, owner_user, capacity, capacity_url):
    from decimal import Decimal
    capacity.used = Decimal("100")
    capacity.save(update_fields=["used"])
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/release/", {"requested": "50"}, format="json")
    assert response.status_code == 204
    capacity.refresh_from_db()
    assert capacity.used == Decimal("50")


def test_release_below_zero_clamps(api_client_for, owner_user, capacity, capacity_url):
    client = api_client_for(owner_user)
    response = client.post(f"{capacity_url}{capacity.pk}/release/", {"requested": "100"}, format="json")
    assert response.status_code == 204
    capacity.refresh_from_db()
    assert capacity.used == 0


def test_utilization_endpoint(api_client_for, owner_user, capacity, capacity_url):
    from decimal import Decimal
    capacity.used = Decimal("400")
    capacity.save(update_fields=["used"])
    client = api_client_for(owner_user)
    response = client.get(f"{capacity_url}utilization/")
    assert response.status_code == 200
    body = response.json()["data"]
    assert len(body) == 1
    assert body[0]["used"] == "400.0000"
    assert body[0]["remaining"] == "600.0000"
    assert body[0]["utilization_ratio"] == pytest.approx(0.4)


def test_delete_capacity_with_usage_returns_400(api_client_for, owner_user, capacity, capacity_url):
    from decimal import Decimal
    capacity.used = Decimal("100")
    capacity.save(update_fields=["used"])
    client = api_client_for(owner_user)
    response = client.delete(f"{capacity_url}{capacity.pk}/")
    assert response.status_code == 400