# apps/catalog/querysets/unit_of_measure.py

from django.db.models import Q

from apps.catalog.querysets.base import CatalogTenantQuerySet


class UnitOfMeasureQuerySet(CatalogTenantQuerySet):
    def by_code(self, code):
        if not code:
            return self.none()
        return self.filter(code=code)

    def by_type(self, uom_type):
        if not uom_type:
            return self
        return self.filter(uom_type=uom_type)

    def base_units(self):
        return self.filter(is_base_unit=True)

    def active_units(self):
        return self.filter(is_deleted=False, status="active")

    def default_units(self):
        return self.filter(is_deleted=False, is_default=True)

    def search(self, term):
        if not term:
            return self
        term = term.strip()
        if not term:
            return self
        return self.filter(Q(name__icontains=term) | Q(code__icontains=term) | Q(symbol__icontains=term))

    def ordered(self):
        return self.order_by("uom_type", "name", "id")