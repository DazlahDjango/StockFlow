from apps.warehouse.querysets.base import LocationScopedQuerySet


class LocationQuerySet(LocationScopedQuerySet):
    def with_children_count(self):
        from django.db.models import Count
        return self.annotate(children_count=Count("children", distinct=True))

    def detailed(self):
        return self.select_related("parent", "warehouse", "created_by", "updated_by")

    def tree_for_warehouse(self, warehouse):
        if warehouse is None:
            return self.none()
        return self.filter(warehouse=warehouse, is_deleted=False).order_by("path", "code")

    def default_receiving(self):
        return self.filter(is_default_receiving=True, is_deleted=False)

    def default_dispatch(self):
        return self.filter(is_default_dispatch=True, is_deleted=False)

    def default_returns(self):
        return self.filter(is_default_returns=True, is_deleted=False)

    def default_quarantine(self):
        return self.filter(is_default_quarantine=True, is_deleted=False)

    def leaf_nodes(self):
        from django.db.models import Count
        return self.annotate(children_count=Count("children")).filter(children_count=0, is_deleted=False)