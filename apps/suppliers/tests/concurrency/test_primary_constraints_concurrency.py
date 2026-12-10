# apps/suppliers/tests/concurrency/test_primary_constraints_concurrency.py

import threading

from apps.suppliers.services.context import get_context
from apps.suppliers.services.contact import set_primary_contact
from apps.suppliers.tests.factories import SupplierContactFactory

__all__ = [
    "test_concurrent_set_primary_only_one_succeeds",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_concurrent_set_primary_only_one_succeeds(actor, tenant, supplier):
    from django.db import connection

    c1 = SupplierContactFactory(supplier=supplier)
    c2 = SupplierContactFactory(supplier=supplier)

    success = []
    failures = []

    def _set(contact):
        try:
            set_primary_contact(context=_ctx(actor, tenant), supplier=supplier, contact=contact)
            success.append(contact.pk)
        except Exception as exc:
            failures.append(exc)
        finally:
            connection.close()

    threads = [threading.Thread(target=_set, args=(c,)) for c in (c1, c2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    from apps.suppliers.models import SupplierContact
    primaries = SupplierContact.objects.for_tenant(tenant).active_for_supplier(supplier).primary().count()
    assert primaries == 1