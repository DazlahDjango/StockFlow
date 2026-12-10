from apps.sales.managers.base import SoftDeleteSalesManager
from apps.sales.querysets.base import SalesQuerySet

__all__ = ["SalesNoteManager"]


class SalesNoteManager(SoftDeleteSalesManager.from_queryset(SalesQuerySet)):
    def by_order(self, order):
        if order is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(order=order)

    def by_order_id(self, order_id):
        if not order_id:
            return self.get_queryset().none()
        return self.get_queryset().filter(order_id=order_id)

    def by_customer(self, customer):
        if customer is None:
            return self.get_queryset().none()
        return self.get_queryset().filter(customer=customer)

    def by_customer_id(self, customer_id):
        if not customer_id:
            return self.get_queryset().none()
        return self.get_queryset().filter(customer_id=customer_id)

    def by_note_type(self, note_type):
        if not note_type:
            return self.get_queryset()
        if isinstance(note_type, (list, tuple, set)):
            return self.get_queryset().filter(note_type__in=note_type)
        return self.get_queryset().filter(note_type=note_type)

    def by_visibility(self, visibility):
        if not visibility:
            return self.get_queryset()
        if isinstance(visibility, (list, tuple, set)):
            return self.get_queryset().filter(visibility__in=visibility)
        return self.get_queryset().filter(visibility=visibility)

    def pinned(self):
        return self.get_queryset().filter(pinned=True)

    def unpinned(self):
        return self.get_queryset().filter(pinned=False)

    def search(self, term):
        if not term:
            return self.get_queryset()
        from django.db.models import Q
        return self.get_queryset().filter(Q(title__icontains=term) | Q(body__icontains=term))