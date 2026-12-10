# apps/suppliers/querysets/supplier.py

from django.db.models import Count, Q

from apps.suppliers.constants import (
    SUPPLIER_ACTIVE_STATUSES,
    SUPPLIER_INACTIVE_STATUSES,
    SUPPLIER_PURCHASABLE_STATUSES,
    SUPPLIER_SEARCHABLE_FIELDS,
    SUPPLIER_STATUS_TRANSITIONS,
    SUPPLIER_TERMINAL_STATUSES,
    SupplierStatus,
)
from apps.suppliers.querysets.base import SupplierScopedQuerySet


class SupplierQuerySet(SupplierScopedQuerySet):
    def with_status(self, status):
        if not status:
            return self
        if isinstance(status, (list, tuple, set, frozenset)):
            return self.filter(status__in=list(status))
        return self.filter(status=status)

    def active_status(self):
        return self.filter(status__in=list(SUPPLIER_ACTIVE_STATUSES))

    def inactive_status(self):
        return self.filter(status__in=list(SUPPLIER_INACTIVE_STATUSES))

    def purchasable(self):
        return self.filter(status__in=list(SUPPLIER_PURCHASABLE_STATUSES), is_blocked_for_procurement=False, is_deleted=False)
        
    def terminal(self):
        return self.filter(status__in=list(SUPPLIER_TERMINAL_STATUSES))

    def non_terminal(self):
        return self.exclude(status__in=list(SUPPLIER_TERMINAL_STATUSES))

    def with_type(self, supplier_type):
        if not supplier_type:
            return self
        if isinstance(supplier_type, (list, tuple, set, frozenset)):
            return self.filter(type__in=list(supplier_type))
        return self.filter(type=supplier_type)

    def with_risk_level(self, risk_level):
        if not risk_level:
            return self
        if isinstance(risk_level, (list, tuple, set, frozenset)):
            return self.filter(risk_level__in=list(risk_level))
        return self.filter(risk_level=risk_level)

    def with_category(self, category):
        if category is None:
            return self
        return self.filter(categories=category)

    def with_any_category(self, categories):
        if not categories:
            return self
        return self.filter(categories__in=list(categories)).distinct()

    def with_code(self, code):
        if not code:
            return self.none()
        return self.filter(code__iexact=str(code).strip())

    def with_name(self, name):
        if not name:
            return self.none()
        return self.filter(name__iexact=str(name).strip())

    def with_email(self, email):
        if not email:
            return self.none()
        return self.filter(email__iexact=str(email).strip())

    def with_phone(self, phone):
        if not phone:
            return self.none()
        return self.filter(phone=str(phone).strip())

    def with_tax_id(self, tax_id):
        if not tax_id:
            return self.none()
        return self.filter(tax_id__iexact=str(tax_id).strip())

    def with_vat_number(self, vat_number):
        if not vat_number:
            return self.none()
        return self.filter(vat_number__iexact=str(vat_number).strip())

    def with_registration_number(self, registration_number):
        if not registration_number:
            return self.none()
        return self.filter(registration_number__iexact=str(registration_number).strip())

    def with_payment_term(self, payment_term):
        if not payment_term:
            return self
        return self.filter(payment_term=payment_term)

    def with_currency(self, currency):
        if not currency:
            return self
        return self.filter(currency=str(currency).upper())

    def with_country(self, country):
        if not country:
            return self
        return self.filter(country=str(country).upper())

    def with_tag(self, tag):
        if not tag:
            return self
        return self.filter(tags__contains=[str(tag)])

    def with_any_tag(self, tags):
        if not tags:
            return self
        query = Q()
        for tag in tags:
            query |= Q(tags__contains=[str(tag)])
        return self.filter(query)

    def with_capability(self, capability):
        if not capability:
            return self
        return self.filter(capabilities__contains=[str(capability)])

    def search_suppliers(self, term):
        return self.search(term, SUPPLIER_SEARCHABLE_FIELDS)

    def can_transition_to(self, target_status):
        if not target_status:
            return self.none()
        allowed_sources = [source for source, targets in SUPPLIER_STATUS_TRANSITIONS.items() if target_status in targets]
        if not allowed_sources:
            return self.none()
        return self.filter(status__in=allowed_sources, is_deleted=False)

    def blocked(self):
        return self.filter(status=SupplierStatus.BLOCKED)

    def archived(self):
        return self.filter(status=SupplierStatus.ARCHIVED)

    def draft(self):
        return self.filter(status=SupplierStatus.DRAFT)

    def requiring_document_review(self):
        return self.filter(documents__status="pending").distinct()

    def requiring_bank_verification(self):
        return self.filter(bank_accounts__is_verified=False, bank_accounts__is_deleted=False).distinct()

    def with_contacts(self):
        return self.prefetch_related("contacts")

    def with_addresses(self):
        return self.prefetch_related("addresses")

    def with_documents(self):
        return self.prefetch_related("documents")

    def with_categories(self):
        return self.prefetch_related("categories")

    def with_bank_accounts(self):
        return self.prefetch_related("bank_accounts")

    def with_notes(self):
        return self.prefetch_related("supplier_notes")

    def with_aggregates(self):
        return self.annotate(
            contact_count=Count("contacts", filter=Q(contacts__is_deleted=False), distinct=True),
            address_count=Count("addresses", filter=Q(addresses__is_deleted=False), distinct=True),
            document_count=Count("documents", filter=Q(documents__is_deleted=False), distinct=True),
            bank_account_count=Count("bank_accounts", filter=Q(bank_accounts__is_deleted=False), distinct=True),
            note_count=Count("supplier_notes", filter=Q(supplier_notes__is_deleted=False), distinct=True),
        )

    def with_full_detail(self):
        return self.with_relations().with_contacts().with_addresses().with_documents().with_categories().with_bank_accounts().with_notes()

    def for_lookup(self):
        return self.active_status().active().only("id", "name", "code", "status", "type")

    def for_export(self):
        return self.with_relations().active().newest_first()