from django.db import models

from apps.tenants.querysets import TenantQuerySet


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
    use_in_migrations = True

    def get_by_slug(self, slug):
        if not slug:
            return None
        return self.by_slug(slug).first()

    def get_active_by_slug(self, slug):
        if not slug:
            return None
        return self.by_slug(slug).active().first()

    def slug_exists(self, slug, *, exclude_id=None):
        if not slug:
            return False
        queryset = self.by_slug(slug)
        if exclude_id is not None:
            queryset = queryset.exclude(pk=exclude_id)
        return queryset.exists()

    def create_tenant(self, *, slug, name, owner, **extra):
        payload = {"slug": slug, "name": name, "owner": owner}
        payload.update(extra)
        return self.create(**payload)