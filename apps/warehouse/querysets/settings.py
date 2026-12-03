from apps.warehouse.querysets.base import SettingsScopedQuerySet


class SettingsQuerySet(SettingsScopedQuerySet):
    def detailed(self):
        return self.select_related("warehouse", "created_by", "updated_by")