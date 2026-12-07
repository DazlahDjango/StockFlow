# apps/suppliers/querysets/supplier_contact.py

from django.db.models import Q

from apps.suppliers.constants import SupplierContactRole
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierContactQuerySet(SupplierScopedQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_supplier_ids(self, supplier_ids):
        if not supplier_ids:
            return self.none()
        return self.filter(supplier_id__in=list(supplier_ids))

    def primary(self):
        return self.filter(is_primary=True)

    def non_primary(self):
        return self.filter(is_primary=False)

    def with_role(self, role):
        if not role:
            return self
        if isinstance(role, (list, tuple, set, frozenset)):
            return self.filter(role__in=list(role))
        return self.filter(role=role)

    def with_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=str(email).strip())

    def with_phone(self, phone):
        if not phone:
            return self.none()
        return self.filter(Q(phone=str(phone).strip()) | Q(mobile=str(phone).strip()))

    def search_contacts(self, term):
        return self.search(term, ("name", "email", "phone", "mobile", "department", "title"))

    def active_for_supplier(self, supplier):
        return self.for_supplier(supplier).active()

    def primary_for_supplier(self, supplier):
        return self.for_supplier(supplier).active().primary()

    def with_supplier(self):
        return self.select_related("supplier")

    def with_relations(self):
        return self.with_tenant().with_supplier().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("-is_primary", "name")