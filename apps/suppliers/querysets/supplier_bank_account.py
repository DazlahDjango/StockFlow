# apps/suppliers/querysets/supplier_bank_account.py

from apps.suppliers.constants import SupplierBankAccountType
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierBankAccountQuerySet(SupplierScopedQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_supplier_ids(self, supplier_ids):
        if not supplier_ids:
            return self.none()
        return self.filter(supplier_id__in=list(supplier_ids))

    def with_type(self, account_type):
        if not account_type:
            return self
        if isinstance(account_type, (list, tuple, set, frozenset)):
            return self.filter(account_type__in=list(account_type))
        return self.filter(account_type=account_type)

    def verified(self):
        return self.filter(is_verified=True)

    def unverified(self):
        return self.filter(is_verified=False)

    def primary(self):
        return self.filter(is_primary=True)

    def default_for_supplier(self, supplier):
        return self.for_supplier(supplier).active().primary()

    def with_currency(self, currency):
        if not currency:
            return self
        return self.filter(currency=str(currency).upper())

    def with_bank_name(self, bank_name):
        if not bank_name:
            return self
        return self.filter(bank_name__iexact=str(bank_name).strip())

    def search_bank_accounts(self, term):
        return self.search(term, ("account_name", "account_holder", "bank_name", "branch"))

    def active_for_supplier(self, supplier):
        return self.for_supplier(supplier).active()

    def with_supplier(self):
        return self.select_related("supplier")

    def with_relations(self):
        return self.with_tenant().with_supplier().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("-is_primary", "-is_verified", "account_name")