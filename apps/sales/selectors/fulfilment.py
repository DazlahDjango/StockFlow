# apps/sales/selectors/fulfilment.py

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.exceptions import FulfilmentNotFound
from apps.sales.models import Fulfilment
from apps.sales.selectors.base import SalesSelector

__all__ = ["FulfilmentSelector"]


class FulfilmentSelector:
    @staticmethod
    def _qs(actor):
        SalesSelector.assert_tenant(actor)
        qs = Fulfilment.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.fulfilment_queryset(qs, actor)

    @staticmethod
    def list_fulfilments(*, actor, filters=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        qs = FulfilmentSelector._qs(actor)
        filters = filters or {}
        if filters.get("order_id"):
            qs = qs.by_order_id(filters["order_id"])
        if filters.get("warehouse_id"):
            qs = qs.by_warehouse(filters["warehouse_id"])
        if filters.get("status"):
            qs = qs.by_status(filters["status"])
        if filters.get("active_only"):
            qs = qs.active()
        return qs.with_full_detail().newest_first()

    @staticmethod
    def get_fulfilment(*, actor, fulfilment_id):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        fulfilment = FulfilmentSelector._qs(actor).with_full_detail().filter(pk=fulfilment_id).first()
        if fulfilment is None:
            raise FulfilmentNotFound("Fulfilment not found.")
        SalesAssertions.assert_fulfilment_in_tenant(actor, fulfilment)
        return fulfilment

    @staticmethod
    def get_active(*, actor):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.FULFILMENT_VIEW)
        return FulfilmentSelector._qs(actor).active().with_full_detail().oldest_first()