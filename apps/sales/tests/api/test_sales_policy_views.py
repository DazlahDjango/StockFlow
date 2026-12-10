# apps/sales/tests/api/test_sales_policy_views.py

import pytest


@pytest.mark.django_db
def test_list_policies(api_client, url, sales_policy):
    resp = api_client.get(f"{url}/policies/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_policy(api_client, url, sales_policy):
    resp = api_client.get(f"{url}/policies/{sales_policy.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_update_policy(api_client, url, sales_policy):
    resp = api_client.patch(f"{url}/policies/{sales_policy.pk}/", {"value": {"value": True}}, format="json")
    assert resp.status_code in (200, 400)


@pytest.mark.django_db
def test_snapshot(api_client, url, sales_policy):
    resp = api_client.get(f"{url}/policies/snapshot/")
    assert resp.status_code == 200