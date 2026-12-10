# apps/sales/tests/api/test_customer_contact_views.py

import pytest


@pytest.mark.django_db
def test_list_contacts_requires_customer_id(api_client, url):
    resp = api_client.get(f"{url}/customer-contacts/")
    assert resp.status_code == 400


@pytest.mark.django_db
def test_list_contacts(api_client, url, customer, actor):
    from apps.sales.services.customer.customer_contact import CustomerContactService
    CustomerContactService.create_contact(actor=actor, customer_id=customer.pk, first_name="Jane")
    resp = api_client.get(f"{url}/customer-contacts/?customer_id={customer.pk}")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_create_contact(api_client, url, customer):
    payload = {"customer_id": str(customer.pk), "first_name": "Jane", "email": "jane@test.local"}
    resp = api_client.post(f"{url}/customer-contacts/", payload, format="json")
    assert resp.status_code == 201


@pytest.mark.django_db
def test_update_contact(api_client, url, customer):
    from apps.sales.tests.factories.customer import CustomerFactory
    from apps.sales.models import CustomerContact
    contact = CustomerContact.objects.create(tenant=customer.tenant, customer=customer, contact_type="general", first_name="A")
    resp = api_client.patch(f"{url}/customer-contacts/{contact.pk}/", {"last_name": "B"}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_set_primary_requires_existing(api_client, url, customer):
    from apps.sales.models import CustomerContact
    contact = CustomerContact.objects.create(tenant=customer.tenant, customer=customer, contact_type="primary", first_name="A")
    resp = api_client.post(f"{url}/customer-contacts/{contact.pk}/primary/", {}, format="json")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_deactivate_contact(api_client, url, customer):
    from apps.sales.models import CustomerContact
    contact = CustomerContact.objects.create(tenant=customer.tenant, customer=customer, contact_type="general", first_name="A")
    resp = api_client.post(f"{url}/customer-contacts/{contact.pk}/deactivate/", {}, format="json")
    assert resp.status_code == 200