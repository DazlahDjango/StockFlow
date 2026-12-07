# apps/sales/access/scoping.py

from django.db.models import Q

__all__ = ["SalesScoping"]


class SalesScoping:
    @staticmethod
    def order_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        warehouse_ids = getattr(actor, "warehouse_ids", None) or frozenset()
        user_id = getattr(actor, "user_id", None)
        visibility = Q(assigned_to_id=user_id) | Q(created_by_id=user_id)
        if warehouse_ids:
            visibility |= Q(warehouse_id__in=warehouse_ids)
        return scoped.filter(visibility)

    @staticmethod
    def reservation_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        warehouse_ids = getattr(actor, "warehouse_ids", None) or frozenset()
        if not warehouse_ids:
            return scoped
        return scoped.filter(warehouse_id__in=warehouse_ids)

    @staticmethod
    def fulfilment_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        warehouse_ids = getattr(actor, "warehouse_ids", None) or frozenset()
        if not warehouse_ids:
            return scoped
        return scoped.filter(warehouse_id__in=warehouse_ids)

    @staticmethod
    def dispatch_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        warehouse_ids = getattr(actor, "warehouse_ids", None) or frozenset()
        if not warehouse_ids:
            return scoped
        return scoped.filter(warehouse_id__in=warehouse_ids)

    @staticmethod
    def return_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        warehouse_ids = getattr(actor, "warehouse_ids", None) or frozenset()
        if not warehouse_ids:
            return scoped
        return scoped.filter(Q(warehouse_id__in=warehouse_ids) | Q(warehouse__isnull=True))

    @staticmethod
    def customer_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        user_id = getattr(actor, "user_id", None)
        return scoped.filter(Q(sales_rep_id=user_id) | Q(created_by_id=user_id))

    @staticmethod
    def cancellation_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        return queryset.filter(tenant_id=actor.tenant_id)

    @staticmethod
    def note_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        scoped = queryset.filter(tenant_id=actor.tenant_id)
        if getattr(actor, "is_tenant_admin", False) or getattr(actor, "is_platform_admin", False):
            return scoped
        user_id = getattr(actor, "user_id", None)
        return scoped.filter(Q(visibility="tenant") | Q(visibility="team") | Q(created_by_id=user_id))

    @staticmethod
    def policy_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        return queryset.filter(tenant_id=actor.tenant_id)

    @staticmethod
    def sequence_queryset(queryset, actor):
        if queryset is None or actor is None:
            return queryset.none()
        return queryset.filter(tenant_id=actor.tenant_id)