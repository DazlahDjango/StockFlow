# apps/sales/tests/services/test_customer_management.py

from decimal import Decimal

import pytest

from apps.sales.constants import CustomerStatus, CustomerTier, CustomerType
from apps.sales.exceptions import (
    CustomerBlacklisted,
    CustomerCreditExceeded,
    CustomerNotActive,
    SalesValidationError,
)
from apps.sales.models import Customer
from apps.sales.services.customer.customer_contact import CustomerContactService
from apps.sales.services.customer.customer_management import CustomerManagementService
from apps.sales.services.customer.customer_validation import CustomerValidationService
from apps.sales.tests.factories.customer import CustomerFactory


@pytest.mark.django_db
def test_create_customer_generates_number(sales_actor, sales_tenant):
    customer = CustomerManagementService.create_customer(actor=sales_actor, name="Acme", request=None)
    assert customer.pk is not None
    assert str(customer.tenant_id) == str(sales_tenant.pk)
    assert customer.customer_number.startswith("CU")


@pytest.mark.django_db
def test_create_customer_rejects_empty_name(sales_actor):
    with pytest.raises(SalesValidationError):
        CustomerManagementService.create_customer(actor=sales_actor, name="", request=None)


@pytest.mark.django_db
def test_create_customer_rejects_duplicate_email(sales_actor, sales_tenant):
    CustomerFactory(tenant=sales_tenant, email="dup@test.local")
    with pytest.raises(SalesValidationError):
        CustomerManagementService.create_customer(actor=sales_actor, name="X", email="dup@test.local", request=None)


@pytest.mark.django_db
def test_update_customer(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, name="Old")
    updated = CustomerManagementService.update_customer(actor=sales_actor, customer=customer, name="New", tier=CustomerTier.PLATINUM, request=None)
    assert updated.name == "New"
    assert updated.tier == CustomerTier.PLATINUM


@pytest.mark.django_db
def test_change_status(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    updated = CustomerManagementService.change_status(actor=sales_actor, customer=customer, target_status=CustomerStatus.SUSPENDED, reason="test", request=None)
    assert updated.status == CustomerStatus.SUSPENDED


@pytest.mark.django_db
def test_blacklist_customer(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    blacklisted = CustomerManagementService.blacklist_customer(actor=sales_actor, customer=customer, reason="fraud", request=None)
    assert blacklisted.status == CustomerStatus.BLACKLISTED
    assert blacklisted.blacklisted_reason == "fraud"


@pytest.mark.django_db
def test_blacklist_requires_reason(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    with pytest.raises(SalesValidationError):
        CustomerManagementService.blacklist_customer(actor=sales_actor, customer=customer, reason="", request=None)


@pytest.mark.django_db
def test_unblacklist_customer(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    CustomerManagementService.blacklist_customer(actor=sales_actor, customer=customer, reason="fraud", request=None)
    unblacklisted = CustomerManagementService.unblacklist_customer(actor=sales_actor, customer=customer, request=None)
    assert unblacklisted.status == CustomerStatus.SUSPENDED


@pytest.mark.django_db
def test_soft_delete_customer(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant)
    CustomerManagementService.soft_delete_customer(actor=sales_actor, customer=customer, request=None)
    assert not Customer.objects.for_tenant(sales_tenant).filter(pk=customer.pk).exists()
    assert Customer.all_objects.for_tenant(sales_tenant).filter(pk=customer.pk).exists()


@pytest.mark.django_db
def test_adjust_credit(sales_actor, sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, credit_used=Decimal("100"))
    updated = CustomerManagementService.adjust_credit_used(actor=sales_actor, customer=customer, delta=Decimal("50"), request=None)
    assert updated.credit_used == Decimal("150")
    updated2 = CustomerManagementService.adjust_credit_used(actor=sales_actor, customer=updated, delta=Decimal("-500"), request=None)
    assert updated2.credit_used == Decimal("0")


@pytest.mark.django_db
def test_credit_limit_enforced(sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, credit_limit=Decimal("100"), credit_used=Decimal("50"))
    with pytest.raises(CustomerCreditExceeded):
        CustomerValidationService.assert_credit_available(customer=customer, amount=Decimal("100"))


@pytest.mark.django_db
def test_assert_operable_blacklisted(sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, status=CustomerStatus.BLACKLISTED)
    with pytest.raises(CustomerBlacklisted):
        CustomerValidationService.assert_customer_operable(customer)


@pytest.mark.django_db
def test_assert_operable_suspended(sales_tenant):
    customer = CustomerFactory(tenant=sales_tenant, status=CustomerStatus.SUSPENDED)
    with pytest.raises(CustomerNotActive):
        CustomerValidationService.assert_customer_operable(customer)


@pytest.mark.django_db
def test_create_contact(sales_actor, sales_customer):
    contact = CustomerContactService.create_contact(actor=sales_actor, customer_id=sales_customer.pk, first_name="Jane", email="jane@test.local")
    assert contact.pk is not None
    assert contact.is_active is True


@pytest.mark.django_db
def test_update_contact(sales_actor, sales_customer):
    contact = CustomerContactService.create_contact(actor=sales_actor, customer_id=sales_customer.pk, first_name="Jane")
    updated = CustomerContactService.update_contact(actor=sales_actor, contact=contact, last_name="Doe")
    assert updated.last_name == "Doe"


@pytest.mark.django_db
def test_set_primary_contact(sales_actor, sales_customer):
    first = CustomerContactService.create_contact(actor=sales_actor, customer_id=sales_customer.pk, first_name="A", contact_type="primary", is_primary=True)
    second = CustomerContactService.create_contact(actor=sales_actor, customer_id=sales_customer.pk, first_name="B", contact_type="primary")
    CustomerContactService.set_primary_contact(actor=sales_actor, contact=second)
    first.refresh_from_db()
    second.refresh_from_db()
    assert first.is_primary is False
    assert second.is_primary is True


@pytest.mark.django_db
def test_delete_contact(sales_actor, sales_customer):
    contact = CustomerContactService.create_contact(actor=sales_actor, customer_id=sales_customer.pk, first_name="X")
    CustomerContactService.delete_contact(actor=sales_actor, contact=contact)
    from apps.sales.models import CustomerContact
    assert not CustomerContact.objects.for_tenant(sales_actor.tenant_id).filter(pk=contact.pk).exists()