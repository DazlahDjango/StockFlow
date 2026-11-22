from django.db import models

from apps.tenants.constants import DomainStatus


class DomainQuerySet(models.QuerySet):
    def pending(self):
        return self.filter(status=DomainStatus.PENDING)

    def verified(self):
        return self.filter(status=DomainStatus.VERIFIED)

    def failed(self):
        return self.filter(status=DomainStatus.FAILED)

    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def by_hostname(self, hostname):
        if not hostname:
            return self.none()
        return self.filter(hostname__iexact=hostname.strip().lower())

    def verified_for_hostname(self, hostname):
        return self.by_hostname(hostname).verified()

    def primary_for_tenant(self, tenant):
        return self.for_tenant(tenant).filter(is_primary=True)

    def all_domains(self):
        return self