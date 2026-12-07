# apps/suppliers/querysets/supplier_document.py

from django.utils import timezone

from apps.suppliers.constants import SupplierDocumentStatus, SupplierDocumentType
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierDocumentQuerySet(SupplierScopedQuerySet):
    def for_supplier(self, supplier):
        if supplier is None:
            return self.none()
        return self.filter(supplier=supplier)

    def for_supplier_ids(self, supplier_ids):
        if not supplier_ids:
            return self.none()
        return self.filter(supplier_id__in=list(supplier_ids))

    def with_type(self, document_type):
        if not document_type:
            return self
        if isinstance(document_type, (list, tuple, set, frozenset)):
            return self.filter(document_type__in=list(document_type))
        return self.filter(document_type=document_type)

    def with_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set, frozenset)):
            return self.filter(status__in=list(status))
        return self.filter(status=status)

    def pending(self):
        return self.filter(status=SupplierDocumentStatus.PENDING)

    def approved(self):
        return self.filter(status=SupplierDocumentStatus.APPROVED)

    def rejected(self):
        return self.filter(status=SupplierDocumentStatus.REJECTED)

    def expired(self):
        return self.filter(status=SupplierDocumentStatus.EXPIRED)

    def contracts(self):
        return self.filter(document_type=SupplierDocumentType.CONTRACT)

    def tax_certificates(self):
        return self.filter(document_type=SupplierDocumentType.TAX_CERTIFICATE)

    def expiring_before(self, date):
        if date is None:
            return self
        return self.filter(expires_at__isnull=False, expires_at__lte=date)

    def expiring_within_days(self, days):
        if days is None:
            return self
        cutoff = timezone.now().date() + timezone.timedelta(days=int(days))
        return self.filter(expires_at__isnull=False, expires_at__lte=cutoff, expires_at__gte=timezone.now().date())

    def already_expired(self):
        return self.filter(expires_at__isnull=False, expires_at__lt=timezone.now().date())

    def without_expiry(self):
        return self.filter(expires_at__isnull=True)

    def verified(self):
        return self.filter(is_verified=True)

    def unverified(self):
        return self.filter(is_verified=False)

    def search_documents(self, term):
        return self.search(term, ("title", "file_name", "description"))

    def active_for_supplier(self, supplier):
        return self.for_supplier(supplier).active()

    def with_supplier(self):
        return self.select_related("supplier")

    def with_relations(self):
        return self.with_tenant().with_supplier().with_creator().with_deleter()

    def ordered(self):
        return self.order_by("-created_at")