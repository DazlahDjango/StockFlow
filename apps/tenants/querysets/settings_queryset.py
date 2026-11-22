from django.db import models


class SettingsQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)

    def for_tenant_id(self, tenant_id):
        if tenant_id is None:
            return self.none()
        return self.filter(tenant_id=tenant_id)

    def single_for_tenant(self, tenant):
        return self.for_tenant(tenant).first()

    def all_settings(self):
        return self