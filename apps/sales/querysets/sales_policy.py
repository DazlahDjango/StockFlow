# apps/sales/querysets/sales_policy.py

from apps.sales.querysets.base import SalesQuerySet


class SalesPolicyQuerySet(SalesQuerySet):
    def with_full_detail(self):
        return self.with_tenant().with_actor()

    def by_key(self, key):
        if not key:
            return self.none()
        return self.filter(key=key)

    def by_keys(self, keys):
        if not keys:
            return self
        return self.filter(key__in=keys)

    def enabled(self):
        return self.filter(is_enabled=True)

    def disabled(self):
        return self.filter(is_enabled=False)

    def required(self):
        return self.filter(is_required=True)

    def optional(self):
        return self.filter(is_required=False)

    def overridable(self):
        return self.filter(is_overridable=True)

    def locked(self):
        return self.filter(is_overridable=False)

    def for_update(self):
        return self.select_for_update()

    def lock_for_transition(self):
        return self.select_for_update().filter(is_deleted=False)

    def ordered_by_key(self):
        return self.order_by("key")

    def ordered_by_group(self):
        return self.order_by("group", "key")