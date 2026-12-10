# apps/suppliers/tests/factories/supplier_document.py

import factory
from django.core.files.base import ContentFile
from factory.django import DjangoModelFactory

from apps.suppliers.constants import SupplierDocumentStatus, SupplierDocumentType
from apps.suppliers.models import SupplierDocument
from apps.suppliers.tests.factories.supplier import SupplierFactory
from apps.suppliers.tests.factories.user import UserFactory

__all__ = ["SupplierDocumentFactory"]


class SupplierDocumentFactory(DjangoModelFactory):
    class Meta:
        model = SupplierDocument

    tenant = factory.LazyAttribute(lambda o: o.supplier.tenant)
    supplier = factory.SubFactory(SupplierFactory)
    document_type = SupplierDocumentType.CONTRACT
    status = SupplierDocumentStatus.PENDING
    title = factory.Sequence(lambda n: f"Document {n}")
    description = ""
    file = factory.LazyAttribute(lambda o: ContentFile(b"dummy-document-content", name=f"{o.title}.txt"))
    file_name = factory.LazyAttribute(lambda o: f"{o.title}.txt")
    file_extension = "txt"
    mime_type = "text/plain"
    size_bytes = 22
    checksum = factory.Sequence(lambda n: f"checksum{n:064d}")
    version = 1
    expires_at = None
    is_verified = False
    rejection_reason = ""
    metadata = factory.LazyFunction(dict)
    created_by = factory.SubFactory(UserFactory)
    updated_by = factory.LazyAttribute(lambda o: o.created_by)