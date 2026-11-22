from django.db import models

from apps.tenants.querysets import DomainQuerySet


class DomainManager(models.Manager.from_queryset(DomainQuerySet)):
    use_in_migrations = True

    def resolve_verified(self, hostname):
        if not hostname:
            return None
        return self.verified_for_hostname(hostname).first()

    def hostname_exists(self, hostname, *, exclude_id=None):
        if not hostname:
            return False
        queryset = self.by_hostname(hostname)
        if exclude_id is not None:
            queryset = queryset.exclude(pk=exclude_id)
        return queryset.exists()