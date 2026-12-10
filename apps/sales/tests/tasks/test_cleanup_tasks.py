# apps/sales/tests/tasks/test_cleanup_tasks.py

import pytest
from django.utils import timezone


@pytest.mark.django_db
def test_purge_expired_audit_removes_old_sales_events(stale_audit_event):
    from apps.common.models import AuditEvent
    from apps.sales.tasks.cleanup import purge_expired_audit

    pre = AuditEvent.objects.filter(pk=stale_audit_event.pk).exists()
    assert pre is True

    result = purge_expired_audit(retention_days=30)
    assert result["deleted"] >= 1
    assert not AuditEvent.objects.filter(pk=stale_audit_event.pk).exists()


@pytest.mark.django_db
def test_purge_expired_audit_preserves_recent_events(tenant, owner):
    from apps.common.constants import AuditAction
    from apps.common.models import AuditEvent
    from apps.sales.tasks.cleanup import purge_expired_audit

    recent = AuditEvent.objects.create(
        tenant=tenant,
        actor=owner,
        action=AuditAction.UPDATE,
        target_type="sales.sales_order",
        target_id="recent-id",
    )
    purge_expired_audit(retention_days=30)
    assert AuditEvent.objects.filter(pk=recent.pk).exists()


@pytest.mark.django_db
def test_purge_expired_audit_preserves_other_apps(stale_audit_event, tenant, owner):
    from datetime import timedelta
    from apps.common.constants import AuditAction
    from apps.common.models import AuditEvent
    from apps.sales.tasks.cleanup import purge_expired_audit

    other_event = AuditEvent.objects.create(
        tenant=tenant,
        actor=owner,
        action=AuditAction.UPDATE,
        target_type="warehouse.warehouse",
        target_id="wh-1",
    )
    AuditEvent.objects.filter(pk=other_event.pk).update(created_at=timezone.now() - timedelta(days=400))
    other_event.refresh_from_db()

    purge_expired_audit(retention_days=30)
    assert AuditEvent.objects.filter(pk=other_event.pk).exists()


@pytest.mark.django_db
def test_purge_soft_deleted_removes_old_customer(tenant):
    from datetime import timedelta
    from apps.sales.models import Customer
    from apps.sales.tasks.cleanup import purge_soft_deleted
    from apps.sales.tests.factories.customer import CustomerFactory

    customer = CustomerFactory(tenant=tenant)
    customer.soft_delete()
    Customer.all_objects.filter(pk=customer.pk).update(deleted_at=timezone.now() - timedelta(days=365))

    result = purge_soft_deleted(retention_days=180)
    assert result.get("Customer", 0) >= 1
    assert not Customer.all_objects.filter(pk=customer.pk).exists()


@pytest.mark.django_db
def test_purge_soft_deleted_preserves_recent(tenant):
    from apps.sales.models import Customer
    from apps.sales.tasks.cleanup import purge_soft_deleted
    from apps.sales.tests.factories.customer import CustomerFactory

    customer = CustomerFactory(tenant=tenant)
    customer.soft_delete()

    purge_soft_deleted(retention_days=180)
    assert Customer.all_objects.filter(pk=customer.pk).exists()


@pytest.mark.django_db
def test_purge_expired_idempotency_clears_old_keys(tenant, owner, warehouse, customer):
    from datetime import timedelta
    from apps.sales.models import SalesOrder
    from apps.sales.tasks.cleanup import purge_expired_idempotency
    from apps.sales.tests.factories.sales_order import SalesOrderFactory

    order = SalesOrderFactory(
        tenant=tenant,
        warehouse=warehouse,
        customer=customer,
        idempotency_key="old-key-1",
    )
    SalesOrder.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(days=30))

    result = purge_expired_idempotency(older_than_days=7)
    assert result["cleared"] >= 1
    order.refresh_from_db()
    assert order.idempotency_key == ""


@pytest.mark.django_db
def test_purge_expired_idempotency_preserves_recent_keys(tenant, warehouse, customer):
    from apps.sales.models import SalesOrder
    from apps.sales.tasks.cleanup import purge_expired_idempotency
    from apps.sales.tests.factories.sales_order import SalesOrderFactory

    order = SalesOrderFactory(
        tenant=tenant,
        warehouse=warehouse,
        customer=customer,
        idempotency_key="fresh-key-1",
    )

    purge_expired_idempotency(older_than_days=7)
    order.refresh_from_db()
    assert order.idempotency_key == "fresh-key-1"


@pytest.mark.django_db
def test_purge_expired_idempotency_skips_blank_keys(tenant, warehouse, customer):
    from datetime import timedelta
    from apps.sales.models import SalesOrder
    from apps.sales.tasks.cleanup import purge_expired_idempotency
    from apps.sales.tests.factories.sales_order import SalesOrderFactory

    order = SalesOrderFactory(tenant=tenant, warehouse=warehouse, customer=customer, idempotency_key="")
    SalesOrder.objects.filter(pk=order.pk).update(created_at=timezone.now() - timedelta(days=30))

    result = purge_expired_idempotency(older_than_days=7)
    order.refresh_from_db()
    assert order.idempotency_key == ""