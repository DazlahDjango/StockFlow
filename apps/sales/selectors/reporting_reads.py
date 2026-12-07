# apps/sales/selectors/reporting_reads.py

from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, F, Q, Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.access.scoping import SalesScoping
from apps.sales.constants import (
    DispatchStatus,
    ReturnStatus,
    SalesOrderStatus,
)
from apps.sales.models import Customer, Dispatch, ReturnOrder, SalesOrder, SalesOrderLine
from apps.sales.selectors.base import SalesSelector

__all__ = ["ReportingReadSelector"]


class ReportingReadSelector:
    @staticmethod
    def _orders(actor):
        SalesSelector.assert_tenant(actor)
        qs = SalesOrder.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.order_queryset(qs, actor)

    @staticmethod
    def _dispatches(actor):
        qs = Dispatch.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.dispatch_queryset(qs, actor)

    @staticmethod
    def _returns(actor):
        qs = ReturnOrder.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.return_queryset(qs, actor)

    @staticmethod
    def _customers(actor):
        qs = Customer.objects.for_tenant(actor.tenant_id).active()
        return SalesScoping.customer_queryset(qs, actor)

    @staticmethod
    def sales_summary(*, actor, start_date=None, end_date=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.RESERVED, SalesOrderStatus.PARTIALLY_RESERVED, SalesOrderStatus.PARTIALLY_FULFILLED, SalesOrderStatus.FULFILLED, SalesOrderStatus.PARTIALLY_DISPATCHED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        aggregate = qs.aggregate(
            order_count=Count("id", distinct=True),
            total_amount=Sum("total_amount"),
            total_discount=Sum("discount_amount"),
            total_tax=Sum("tax_amount"),
            total_quantity=Sum("total_ordered_quantity"),
        )
        return {
            "order_count": aggregate.get("order_count") or 0,
            "total_amount": aggregate.get("total_amount") or Decimal("0"),
            "total_discount": aggregate.get("total_discount") or Decimal("0"),
            "total_tax": aggregate.get("total_tax") or Decimal("0"),
            "total_quantity": aggregate.get("total_quantity") or Decimal("0"),
            "start_date": start_date,
            "end_date": end_date,
        }

    @staticmethod
    def sales_by_day(*, actor, start_date=None, end_date=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        rows = qs.annotate(day=TruncDate("created_at")).values("day").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("day")
        return list(rows)

    @staticmethod
    def sales_by_month(*, actor, start_date=None, end_date=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        rows = qs.annotate(month=TruncMonth("created_at")).values("month").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("month")
        return list(rows)

    @staticmethod
    def sales_by_customer(*, actor, start_date=None, end_date=None, limit=50):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        rows = qs.values("customer_id", "customer_name").annotate(order_count=Count("id"), total_amount=Sum("total_amount")).order_by("-total_amount")[:limit]
        return list(rows)

    @staticmethod
    def sales_by_product(*, actor, start_date=None, end_date=None, limit=50):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = SalesOrderLine.objects.for_tenant(actor.tenant_id).active().filter(order__in=ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED]))
        if start_date is not None:
            qs = qs.filter(order__created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(order__created_at__lte=end_date)
        rows = qs.values("sku", "product_name").annotate(line_count=Count("id"), total_quantity=Sum("quantity_ordered"), total_amount=Sum("total_amount")).order_by("-total_amount")[:limit]
        return list(rows)

    @staticmethod
    def dispatch_summary(*, actor, start_date=None, end_date=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._dispatches(actor)
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        aggregate = qs.aggregate(
            total=Count("id"),
            delivered=Count("id", filter=Q(status=DispatchStatus.DELIVERED)),
            in_transit=Count("id", filter=Q(status=DispatchStatus.IN_TRANSIT)),
            failed=Count("id", filter=Q(status=DispatchStatus.FAILED)),
            total_quantity=Sum("quantity_dispatched"),
        )
        return {
            "total": aggregate.get("total") or 0,
            "delivered": aggregate.get("delivered") or 0,
            "in_transit": aggregate.get("in_transit") or 0,
            "failed": aggregate.get("failed") or 0,
            "total_quantity": aggregate.get("total_quantity") or Decimal("0"),
        }

    @staticmethod
    def return_summary(*, actor, start_date=None, end_date=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._returns(actor)
        if start_date is not None:
            qs = qs.filter(created_at__gte=start_date)
        if end_date is not None:
            qs = qs.filter(created_at__lte=end_date)
        aggregate = qs.aggregate(
            total=Count("id"),
            completed=Count("id", filter=Q(status=ReturnStatus.COMPLETED)),
            restocked=Count("id", filter=Q(status=ReturnStatus.RESTOCKED)),
            written_off=Count("id", filter=Q(status=ReturnStatus.WRITTEN_OFF)),
            total_quantity=Sum("quantity_returned"),
            total_refund=Sum("refund_amount"),
        )
        return {
            "total": aggregate.get("total") or 0,
            "completed": aggregate.get("completed") or 0,
            "restocked": aggregate.get("restocked") or 0,
            "written_off": aggregate.get("written_off") or 0,
            "total_quantity": aggregate.get("total_quantity") or Decimal("0"),
            "total_refund": aggregate.get("total_refund") or Decimal("0"),
        }

    @staticmethod
    def customer_value_report(*, actor, start_date=None, end_date=None, limit=100):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        base = ReportingReadSelector._orders(actor).filter(status__in=[SalesOrderStatus.CONFIRMED, SalesOrderStatus.DISPATCHED, SalesOrderStatus.COMPLETED])
        if start_date is not None:
            base = base.filter(created_at__gte=start_date)
        if end_date is not None:
            base = base.filter(created_at__lte=end_date)
        rows = base.values("customer_id", "customer_name").annotate(
            order_count=Count("id"),
            total_amount=Sum("total_amount"),
            avg_order_value=Sum("total_amount") / Count("id"),
        ).order_by("-total_amount")[:limit]
        return list(rows)

    @staticmethod
    def aging_report(*, actor, as_of=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        as_of = as_of or timezone.now()
        buckets = {"current": Decimal("0"), "30": Decimal("0"), "60": Decimal("0"), "90": Decimal("0"), "90_plus": Decimal("0")}
        qs = ReportingReadSelector._orders(actor).filter(balance_due__gt=0).exclude(status__in=[SalesOrderStatus.CANCELLED, SalesOrderStatus.RETURNED])
        for order in qs:
            days = (as_of - order.created_at).days
            if days <= 30:
                buckets["current"] += order.balance_due
            elif days <= 60:
                buckets["30"] += order.balance_due
            elif days <= 90:
                buckets["60"] += order.balance_due
            elif days <= 120:
                buckets["90"] += order.balance_due
            else:
                buckets["90_plus"] += order.balance_due
        return buckets

    @staticmethod
    def top_customers(*, actor, limit=20):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.REPORT_VIEW)
        qs = ReportingReadSelector._customers(actor).with_order_totals().order_by("-total_order_value")[:limit]
        return [{"customer_id": str(c.pk), "customer_number": c.customer_number, "name": c.name, "order_count": getattr(c, "order_count", 0), "total_order_value": getattr(c, "total_order_value", Decimal("0"))} for c in qs]