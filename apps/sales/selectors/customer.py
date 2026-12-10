# apps/sales/selectors/customer.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import CustomerNotFound
from apps.sales.models import Customer
from apps.sales.selectors.base import SalesSelector

__all__ = ["CustomerSelector"]


class CustomerSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = Customer.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.customer_queryset(qs, actor)

    @staticmethod
    def list_customers(*, actor, filters=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_VIEW)
        qs = CustomerSelector._qs(actor)
        filters = filters or {}
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("tier"):
            qs = qs.by_tier(filters["tier"])
        if filters.get("customer_type"):
            qs = qs.by_type(filters["customer_type"])
        if filters.get("search"):
            qs = qs.search(filters["search"])
        return qs.with_full_detail().ordered_by_name()

    @staticmethod
    def get_customer(*, actor, customer_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_VIEW)
        SalesSelector.assert_tenant(actor)
        customer = (
            Customer.objects.for_tenant(actor.tenant_id)
            .filter(pk=customer_id, is_deleted=False)
            .with_full_detail()
            .first()
        )
        if customer is None:
            raise CustomerNotFound("Customer not found.")
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        return customer

    @staticmethod
    def get_customer_by_number(*, actor, customer_number):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_VIEW)
        customer = CustomerSelector._qs(actor).with_full_detail().by_number(customer_number).first()
        if customer is None:
            raise CustomerNotFound("Customer not found.")
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        return customer

    @staticmethod
    def get_blacklisted(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_VIEW)
        return CustomerSelector._qs(actor).blacklisted().with_full_detail().ordered_by_name()

    @staticmethod
    def get_with_outstanding_credit(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_VIEW)
        return CustomerSelector._qs(actor).with_order_totals().ordered_by_name()