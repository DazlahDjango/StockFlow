# apps/catalog/querysets/base.py

from django.db import models
from django.db.models import Q

from apps.common.querysets import TenantScopedQuerySet


class CatalogQuerySet(TenantScopedQuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def alive(self):
        return self.filter(is_deleted=False)

    def dead(self):
        return self.filter(is_deleted=True)

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(name__icontains=term) | Q(slug__icontains=term))

    def ordered(self):
        return self.order_by("name", "id")


class CatalogSoftDeleteQuerySet(CatalogQuerySet):
    def soft_delete(self, *, by=None):
        from django.utils import timezone
        now = timezone.now()
        return self.update(is_deleted=True, deleted_at=now, deleted_by=by, updated_at=now)

    def restore(self):
        from django.utils import timezone
        now = timezone.now()
        return self.update(is_deleted=False, deleted_at=None, deleted_by=None, updated_at=now)


class CatalogTenantQuerySet(CatalogSoftDeleteQuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def active(self):
        return self.filter(is_deleted=False)