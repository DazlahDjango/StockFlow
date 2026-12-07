# apps/suppliers/querysets/supplier_address.py

from apps.suppliers.constants import SupplierAddressType
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierAddressQuerySet(SupplierScopedQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_supplier_ids(self, supplier_ids):
        if not supplier_ids:
            return self.none()
        return self.filter(supplier_id__in=list(supplier_ids))

    def with_type(self, address_type):
        if not address_type:
            return self
        if isinstance(address_type, (list, tuple, set, frozenset)):
            return self.filter(address_type__in=list(address_type))
        return self.filter(address_type=address_type)

    def billing(self):
        return self.filter(address_type=SupplierAddressType.BILLING)

    def shipping(self):
        return self.filter(address_type=SupplierAddressType.SHIPPING)

    def registered(self):
        return self.filter(address_type=SupplierAddressType.REGISTERED)

    def default_for_type(self, address_type):
        return self.filter(address_type=address_type, is_default=True)

    def defaults(self):
        return self.filter(is_default=True)

    def with_country(self, country):
        if not country:
            return self
        return self.filter(country=str(country).upper())

    def with_city(self, city):
        if not city:
            return self
        return self.filter(city__iexact=str(city).strip())

    def with_postal_code(self, postal_code):
        if not postal_code:
            return self
        return self.filter(postal_code__iexact=str(postal_code).strip())

    def search_addresses(self, term):
        return self.search(term, ("label", "line1", "line2", "city", "state", "postal_code"))

    def active_for_supplier(self, supplier):
        return self.for_supplier(supplier).active()

    def with_supplier(self):
        return self.select_related("supplier")

    def with_relations(self):
        return self.with_tenant().with_supplier().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("-is_default", "address_type", "label")