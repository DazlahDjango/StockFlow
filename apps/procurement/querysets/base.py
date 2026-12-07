from django.db import models
from django.db.models import Q, Sum, Value
from django.db.models.functions import Coalesce

from apps.common.querysets import TenantScopedQuerySet


class ProcurementQuerySet(TenantScopedQuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def for_status(self, *statuses):
        return self.filter(status__in=statuses)

    def exclude_status(self, *statuses):
        return self.exclude(status__in=statuses)

    def by_reference(self, reference):
        if not reference:
            return self.none()
        return self.filter(reference=reference)

    def by_external_reference(self, reference):
        if not reference:
            return self.none()
        return self.filter(external_reference=reference)

    def search(self, term):
        if not term:
            return self
        term = str(term).strip()
        if not term:
            return self
        return self.filter(Q(reference__icontains=term) | Q(external_reference__icontains=term))

    def created_between(self, start, end):
        qs = self
        if start is not None:
            qs = qs.filter(created_at__gte=start)
        if end is not None:
            qs = qs.filter(created_at__lte=end)
        return qs

    def updated_between(self, start, end):
        qs = self
        if start is not None:
            qs = qs.filter(updated_at__gte=start)
        if end is not None:
            qs = qs.filter(updated_at__lte=end)
        return qs

    def created_by_user(self, user):
        if user is None or not getattr(user, "pk", None):
            return self.none()
        return self.filter(created_by=user)

    def with_totals(self):
        return self.annotate(
            line_count=Coalesce(models.Count("lines", distinct=True), Value(0)),
        )

    def with_line_aggregate(self, field_name):
        return self.annotate(**{f"aggregate_{field_name}": Coalesce(Sum(f"lines__{field_name}"), Value(0))})

    def order_by_created(self, descending=True):
        return self.order_by("-created_at" if descending else "created_at")

    def order_by_updated(self, descending=True):
        return self.order_by("-updated_at" if descending else "updated_at")

    def order_by_reference(self, descending=False):
        return self.order_by("-reference" if descending else "reference")