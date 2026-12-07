# apps/suppliers/managers/supplier_setting.py

from apps.suppliers.constants import SUPPLIER_DEFAULT_SETTINGS, SupplierSettingKey
from apps.suppliers.managers.base import SupplierManager
from apps.suppliers.querysets.supplier_setting import SupplierSettingQuerySet


class SupplierSettingManager(SupplierManager.from_queryset(SupplierSettingQuerySet)):
    def get_queryset(self):
        return super().get_queryset()

    def for_tenant(self, tenant):
        return self.get_queryset().for_tenant(tenant)

    def get_value(self, tenant, key, default=None):
        setting = self.get_queryset().for_tenant(tenant).active().for_key(key).first()
        if setting is not None and setting.is_enabled:
            return setting.value
        if default is not None:
            return default
        return SUPPLIER_DEFAULT_SETTINGS.get(key)

    def get_many(self, tenant, keys):
        values = {key: SUPPLIER_DEFAULT_SETTINGS.get(key) for key in keys}
        qs = self.get_queryset().for_tenant(tenant).active().for_keys(keys)
        for setting in qs:
            if setting.is_enabled:
                values[setting.key] = setting.value
        return values

    def set_value(self, tenant, key, value, *, actor=None, is_enabled=True):
        existing = self.get_queryset().for_tenant(tenant).for_key(key).first()
        if existing is not None:
            existing.value = value
            existing.is_enabled = is_enabled
            existing.updated_by = actor
            existing.save(update_fields=["value", "is_enabled", "updated_by", "updated_at"])
            return existing
        return self.create(tenant=tenant, key=key, value=value, is_enabled=is_enabled, created_by=actor, updated_by=actor)

    def ensure_defaults(self, tenant, *, actor=None):
        created = []
        for key, value in SUPPLIER_DEFAULT_SETTINGS.items():
            exists = self.get_queryset().for_tenant(tenant).for_key(key).exists()
            if exists:
                continue
            created.append(self.create(tenant=tenant, key=key, value=value, is_enabled=True, created_by=actor, updated_by=actor))
        return created

    def enabled_keys(self, tenant):
        return list(self.get_queryset().for_tenant(tenant).active().enabled().values_list("key", flat=True))

    def reset_to_defaults(self, tenant, *, actor=None):
        for key, value in SUPPLIER_DEFAULT_SETTINGS.items():
            self.set_value(tenant, key, value, actor=actor, is_enabled=True)