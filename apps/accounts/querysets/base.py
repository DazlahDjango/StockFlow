from django.db import models
from django.db.models import Q
from django.utils import timezone


class BaseQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True) if hasattr(self.model, "is_active") else self

    def inactive(self):
        return self.filter(is_active=False) if hasattr(self.model, "is_active") else self.none()

    def by_id(self, pk):
        return self.filter(pk=pk)

    def by_ids(self, ids):
        return self.filter(pk__in=list(ids)) if ids else self.none()

    def newest_first(self):
        return self.order_by("-created_at") if hasattr(self.model, "created_at") else self.order_by("-pk")

    def oldest_first(self):
        return self.order_by("created_at") if hasattr(self.model, "created_at") else self.order_by("pk")

    def created_between(self, start, end):
        if not hasattr(self.model, "created_at"):
            return self.none()
        return self.filter(created_at__gte=start, created_at__lte=end)

    def created_since(self, when):
        if not hasattr(self.model, "created_at"):
            return self.none()
        return self.filter(created_at__gte=when)

    def created_before(self, when):
        if not hasattr(self.model, "created_at"):
            return self.none()
        return self.filter(created_at__lt=when)

    def updated_since(self, when):
        if not hasattr(self.model, "updated_at"):
            return self.none()
        return self.filter(updated_at__gte=when)


class SoftDeleteQuerySet(BaseQuerySet):
    def alive(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)

    def with_deleted(self):
        return self

    def soft_delete(self, *, by=None):
        return self.update(is_deleted=True, deleted_at=timezone.now(), deleted_by=by)

    def restore(self):
        return self.update(is_deleted=False, deleted_at=None, deleted_by=None)

    def hard_delete(self):
        return self.delete()


class TenantScopedQuerySet(SoftDeleteQuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def for_tenants(self, tenants):
        tenant_ids = [t.pk if hasattr(t, "pk") else t for t in (tenants or [])]
        if not tenant_ids:
            return self.none()
        return self.filter(tenant_id__in=tenant_ids)

    def exclude_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.exclude(tenant=tenant)

    def tenant_alive(self, tenant):
        return self.for_tenant(tenant).alive()

    def tenant_deleted(self, tenant):
        return self.for_tenant(tenant).deleted()