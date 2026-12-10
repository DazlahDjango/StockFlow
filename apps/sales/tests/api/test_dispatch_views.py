# apps/sales/tests/api/test_dispatch_views.py

import pytest


@pytest.mark.django_db
def test_list_dispatches(api_client, url, dispatch):
    resp = api_client.get(f"{url}/dispatches/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_retrieve_dispatch(api_client, url, dispatch):
    resp = api_client.get(f"{url}/dispatches/{dispatch.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_dispatch_requires_fulfilment(api_client, url):
    resp = api_client.post(f"{url}/dispatches/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_mark_ready(api_client, url, dispatch):
    resp = api_client.post(f"{url}/dispatches/{dispatch.pk}/ready/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_mark_in_transit(api_client, url, dispatch):
    resp = api_client.post(f"{url}/dispatches/{dispatch.pk}/in-transit/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_mark_delivered(api_client, url, dispatch):
    resp = api_client.post(f"{url}/dispatches/{dispatch.pk}/delivered/", {}, format="json")
    assert resp.status_code in (200, 409)


@pytest.mark.django_db
def test_mark_failed_requires_reason(api_client, url, dispatch):
    resp = api_client.post(f"{url}/dispatches/{dispatch.pk}/failed/", {}, format="json")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_cancel_requires_reason(api_client, url, dispatch):
    resp = api_client.post(f"{url}/dispatches/{dispatch.pk}/cancel/", {}, format="json")
    assert resp.status_code == 400