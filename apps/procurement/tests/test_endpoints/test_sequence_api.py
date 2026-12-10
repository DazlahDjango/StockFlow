import pytest

from apps.procurement.constants import SequenceScope


pytestmark = pytest.mark.django_db


def _base_url(tenant):
    return f"/api/t/{tenant.slug}/procurement/sequences/"


def _detail_url(tenant, sequence_id):
    return f"/api/t/{tenant.slug}/procurement/sequences/{sequence_id}/"


def _reset_url(tenant, sequence_id):
    return f"/api/t/{tenant.slug}/procurement/sequences/{sequence_id}/reset/"


def test_list_requires_auth(tenant):
    from rest_framework.test import APIClient
    client = APIClient()
    response = client.get(_base_url(tenant))
    assert response.status_code in (401, 403)


def test_list_returns_paginated(api_client_for, tenant, owner_user):
    client = api_client_for(owner_user)
    response = client.get(_base_url(tenant))
    assert response.status_code == 200


def test_create_success(api_client_for, tenant, owner_user):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"scope": SequenceScope.PURCHASE_ORDER, "name": "custom_po", "prefix": "PO", "padding": 6, "step": 1},
        format="json",
    )
    assert response.status_code == 201


def test_create_invalid_prefix(api_client_for, tenant, owner_user):
    client = api_client_for(owner_user)
    response = client.post(
        _base_url(tenant),
        data={"scope": SequenceScope.PURCHASE_ORDER, "name": "bad", "prefix": "bad prefix!", "padding": 6},
        format="json",
    )
    assert response.status_code == 400


def test_detail_success(api_client_for, tenant, owner_user):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory(tenant=tenant)
    client = api_client_for(owner_user)
    response = client.get(_detail_url(tenant, seq.pk))
    assert response.status_code == 200


def test_update_success(api_client_for, tenant, owner_user):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory(tenant=tenant)
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, seq.pk), data={"padding": 8}, format="json")
    assert response.status_code == 200
    seq.refresh_from_db()
    assert seq.padding == 8


def test_update_active_toggle(api_client_for, tenant, owner_user):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory(tenant=tenant)
    client = api_client_for(owner_user)
    response = client.patch(_detail_url(tenant, seq.pk), data={"is_active": False}, format="json")
    assert response.status_code == 200
    seq.refresh_from_db()
    assert seq.is_active is False


def test_delete_success(api_client_for, tenant, owner_user):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory(tenant=tenant)
    client = api_client_for(owner_user)
    response = client.delete(_detail_url(tenant, seq.pk))
    assert response.status_code == 200
    seq.refresh_from_db()
    assert seq.is_deleted is True


def test_reset_success(api_client_for, tenant, owner_user):
    from apps.procurement.tests.factories import SequenceFactory
    seq = SequenceFactory(tenant=tenant, next_value=50)
    client = api_client_for(owner_user)
    response = client.post(_reset_url(tenant, seq.pk))
    assert response.status_code == 200
    seq.refresh_from_db()
    assert seq.next_value == 1