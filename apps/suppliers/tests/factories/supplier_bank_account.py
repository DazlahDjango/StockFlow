# apps/suppliers/tests/factories/supplier_bank_account.py

import factory
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SupplierBankAccountType
from apps.suppliers.models import SupplierBankAccount
from apps.suppliers.tests.factories.supplier import SupplierFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierBankAccountFactory"]


class SupplierBankAccountFactory(DjangoModelFactory):
    class Meta:
        model = SupplierBankAccount

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    supplier = factory.SubFactory(SupplierFactory)
    account_type = SupplierBankAccountType.BANK
    account_name = factory.Sequence(lambda n: f"Vendor Account {n}")
    account_holder = factory.LazyAttribute(lambda o: o.supplier.legal_name or o.supplier.name)
    account_number = factory.Sequence(lambda n: f"0123456789{n:03d}")
    bank_name = "Vendor Bank"
    branch = "Main"
    swift = ""
    iban = ""
    routing = ""
    currency = "KES"
    is_primary = False
    is_verified = False
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)