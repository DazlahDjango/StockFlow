# apps/sales/selectors/dispatch.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import DispatchNotFound
from apps.sales.models import Dispatch
from apps.sales.selectors.base import SalesSelector

__all__ = ["DispatchSelector"]


class DispatchSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = Dispatch.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.dispatch_queryset(qs, actor)

    @staticmethod
    def list_dispatches(*, actor, filters=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_VIEW)
        qs = DispatchSelector._qs(actor)
        filters = filters or {}
        if filters.get("order_id"):
            qs = qs.by_order_id(filters["order_id"])
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("carrier"):
            qs = qs.by_carrier(filters["carrier"])
        if filters.get("tracking_number"):
            qs = qs.by_tracking_number(filters["tracking_number"])
        return qs.with_full_detail().newest_first()

    @staticmethod
    def get_dispatch(*, actor, dispatch_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_VIEW)
        dispatch = DispatchSelector._qs(actor).with_full_detail().filter(pk=dispatch_id).first()
        if dispatch is None:
            raise DispatchNotFound("Dispatch not found.")
        SalesAssertions.assert_dispatch_in_tenant(actor, dispatch)
        return dispatch

    @staticmethod
    def get_in_transit(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.DISPATCH_VIEW)
        return DispatchSelector._qs(actor).in_transit().with_full_detail().oldest_first()