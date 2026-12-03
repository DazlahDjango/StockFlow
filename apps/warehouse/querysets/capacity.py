from apps.warehouse.querysets.base import CapacityScopedQuerySet


class CapacityQuerySet(CapacityScopedQuerySet):
    def detailed(self):
        return self.select_related("warehouse", "location", "created_by", "updated_by")

    def enabled(self):
        return self.filter(is_enabled=True, is_deleted=False)

    def for_unit(self, unit):
        if not unit:
            return self
        return self.filter(unit=unit)