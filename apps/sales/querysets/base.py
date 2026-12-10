# apps/sales/querysets/base.py

from django.db import models
from django.db.models import Q
from django.utils import timezone


class SalesQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def created_between(self, start, end):
        filters = Q()
        if start is not None:
            filters &= Q(created_at__gte=start)
        if end is not None:
            filters &= Q(created_at__lte=end)
        return self.filter(filters)

    def updated_between(self, start, end):
        filters = Q()
        if start is not None:
            filters &= Q(updated_at__gte=start)
        if end is not None:
            filters &= Q(updated_at__lte=end)
        return self.filter(filters)

    def created_by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(created_by=user)

    def updated_by_user(self, user):
        if user is None:
            return self.none()
        return self.filter(updated_by=user)

    def recent(self, days=30):
        cutoff = timezone.now() - timezone.timedelta(days=days)
        return self.filter(created_at__gte=cutoff)

    def with_tenant(self):
        return self.select_related("tenant")

    def with_actor(self):
        return self.select_related("created_by", "updated_by")

    def newest_first(self):
        return self.order_by("-created_at")