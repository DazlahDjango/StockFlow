# apps/sales/selectors/return_order.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import ReturnNotFound
from apps.sales.models import ReturnOrder
from apps.sales.selectors.base import SalesSelector

__all__ = ["ReturnOrderSelector"]


class ReturnOrderSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = ReturnOrder.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.return_queryset(qs, actor)

    @staticmethod
    def list_returns(*, actor, filters=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_VIEW)
        qs = ReturnOrderSelector._qs(actor)
        filters = filters or {}
        if filters.get("order_id"):
            qs = qs.by_order_id(filters["order_id"])
        if filters.get("customer_id"):
            qs = qs.by_customer(filters["customer_id"])
        if filters.get("warehouse_id"):
            qs = qs.by_warehouse(filters["warehouse_id"])
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("reason"):
            qs = qs.by_reason(filters["reason"])
        if filters.get("open"):
            qs = qs.open()
        return qs.with_full_detail().newest_first()

    @staticmethod
    def get_return(*, actor, return_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_VIEW)
        record = ReturnOrderSelector._qs(actor).with_full_detail().filter(pk=return_id).first()
        if record is None:
            raise ReturnNotFound("Return not found.")
        SalesAssertions.assert_return_in_tenant(actor, record)
        return record

    @staticmethod
    def get_requiring_approval(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_VIEW)
        return ReturnOrderSelector._qs(actor).requiring_approval().with_full_detail().oldest_first()

    @staticmethod
    def get_requiring_receipt(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.RETURN_VIEW)
        return ReturnOrderSelector._qs(actor).requiring_receipt().with_full_detail().oldest_first()