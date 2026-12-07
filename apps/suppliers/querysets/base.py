# apps/suppliers/querysets/base.py

from django.db import models
from django.db.models import Q
from django.utils import timezone

from apps.suppliers.constants import SUPPLIER_SEARCH_MIN_LENGTH


class SupplierScopedQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def alive_or_deleted(self):
        return self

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
        if user is None:
            return self.none()
        return self.filter(created_by=user)

    def updated_by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(updated_by=user)

    def search(self, term, fields):
        if not term:
            return self
        text = str(term).strip()
        if len(text) < SUPPLIER_SEARCH_MIN_LENGTH:
            return self
        query = Q()
        for field in fields:
            query |= Q(**{f"{field}__icontains": text})
        return self.filter(query)

    def order_by_field(self, field, direction="asc"):
        if not field:
            return self.order_by("-created_at")
        prefix = "-" if str(direction).lower() == "desc" else ""
        return self.order_by(f"{prefix}{field}")

    def with_tenant(self):
        return self.select_related("tenant")

    def with_creator(self):
        return self.select_related("created_by", "updated_by")

    def with_deleter(self):
        return self.select_related("deleted_by")

    def with_relations(self):
        return self.with_tenant().with_creator().with_deleter()

    def newest_first(self):
        return self.order_by("-created_at")

    def oldest_first(self):
        return self.order_by("created_at")

    def recently_updated(self):
        return self.order_by("-updated_at")

    def soft_delete(self, *, by=None):
        return self.update(is_deleted=True, deleted_at=timezone.now(), deleted_by=by, updated_at=timezone.now())

    def restore(self):
        return self.update(is_deleted=False, deleted_at=None, deleted_by=None, updated_at=timezone.now())