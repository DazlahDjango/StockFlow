# apps/sales/selectors/sales_order.py

from django.core.exceptions import ValidationError

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import OrderNotFound
from apps.sales.models import SalesOrder
from apps.sales.selectors.base import SalesSelector

__all__ = ["SalesOrderSelector"]


class SalesOrderSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = SalesOrder.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.order_queryset(qs, actor)

    @staticmethod
    def list_orders(*, actor, filters=None, order_by=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        qs = SalesOrderSelector._qs(actor)
        filters = filters or {}
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("customer_id"):
            qs = qs.by_customer_id(filters["customer_id"])
        if filters.get("warehouse_id"):
            qs = qs.by_warehouse_ids([filters["warehouse_id"]])
        if filters.get("priority"):
            qs = qs.by_priority(filters["priority"])
        if filters.get("search"):
            qs = qs.search(filters["search"])
        if filters.get("overdue"):
            qs = qs.overdue()
        if filters.get("open"):
            qs = qs.open()
        if filters.get("closed"):
            qs = qs.closed()
        if order_by:
            qs = qs.order_by(*order_by)
        else:
            qs = qs.newest_first()
        return qs

    @staticmethod
    def get_order(*, actor, order_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        qs = SalesOrderSelector._qs(actor)
        try:
            order_id = SalesOrder._meta.pk.to_python(order_id)
        except (TypeError, ValueError, ValidationError):
            order = None
        else:
            order = qs.with_full_detail().filter(pk=order_id).first()
        if order is None:
            raise OrderNotFound("Sales order not found.")
        SalesAssertions.assert_order_in_tenant(actor, order)
        return order

    @staticmethod
    def get_order_by_number(*, actor, order_number):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        order = SalesOrderSelector._qs(actor).with_full_detail().by_number(order_number).first()
        if order is None:
            raise OrderNotFound("Sales order not found.")
        SalesAssertions.assert_order_in_tenant(actor, order)
        return order

    @staticmethod
    def get_open_orders(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        return SalesOrderSelector._qs(actor).open().with_full_detail().newest_first()

    @staticmethod
    def get_overdue_orders(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        return SalesOrderSelector._qs(actor).overdue().with_full_detail().newest_first()

    @staticmethod
    def get_pending_approval(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        return SalesOrderSelector._qs(actor).pending_approval().with_full_detail().oldest_first()

    @staticmethod
    def get_on_hold(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        return SalesOrderSelector._qs(actor).on_hold().with_full_detail().newest_first()

    @staticmethod
    def get_customer_orders(*, actor, customer_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.ORDER_VIEW)
        return SalesOrderSelector._qs(actor).by_customer_id(customer_id).with_full_detail().newest_first()