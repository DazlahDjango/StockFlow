# apps/sales/tests/services/test_audit_integration.py

import pytest

from apps.common.models import AuditEvent
from apps.sales.constants import SalesEventType
from apps.sales.services.customer.customer_management import CustomerManagementService
from apps.sales.services.order.order_creation import OrderCreationService


@pytest.mark.django_db
def test_order_creation_audit_event(sales_actor, sales_tenant):
    before = AuditEvent.objects.filter(target_type="sales.sales_order").count()
    OrderCreationService.create_order(actor=sales_actor, data={}, lines=[{"sku": "SKU", "quantity": "1", "unit_price": "10"}])
    after = AuditEvent.objects.filter(target_type="sales.sales_order").count()
    assert after == before + 1


@pytest.mark.django_db
def test_customer_creation_audit_event(sales_actor, sales_tenant):
    before = AuditEvent.objects.filter(target_type="sales.customer").count()
    CustomerManagementService.create_customer(actor=sales_actor, name="Audited", request=None)
    after = AuditEvent.objects.filter(target_type="sales.customer").count()
    assert after == before + 1


@pytest.mark.django_db
def test_customer_audit_records_tenant(sales_actor, sales_tenant):
    customer = CustomerManagementService.create_customer(actor=sales_actor, name="Audited", request=None)
    event = AuditEvent.objects.filter(target_type="sales.customer", target_id=str(customer.pk)).first()
    assert event is not None
    assert event.tenant_id == sales_tenant.pk


@pytest.mark.django_db
def test_customer_audit_records_actor(sales_actor, sales_tenant):
    customer = CustomerManagementService.create_customer(actor=sales_actor, name="Audited", request=None)
    event = AuditEvent.objects.filter(target_type="sales.customer", target_id=str(customer.pk)).first()
    assert str(event.actor_id) == str(sales_actor.user_id)