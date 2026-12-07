# apps/sales/services/customer/customer_contact.py

from django.db import transaction

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import ContactType, SalesEventType
from apps.sales.exceptions import (
    CustomerContactNotFound,
    CustomerNotFound,
    SalesValidationError,
)
from apps.sales.models import Customer, CustomerContact
from apps.sales.services.customer.customer_validation import CustomerValidationService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["CustomerContactService"]


class CustomerContactService:
    @staticmethod
    def _resolve_customer(*, actor, customer_id):
        customer = Customer.objects.for_tenant(actor.tenant_id).active().filter(pk=customer_id).first()
        if customer is None:
            raise CustomerNotFound("Customer not found.")
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        return customer

    @staticmethod
    def _unset_primary(*, actor, customer, contact_type):
        CustomerContact.objects.for_tenant(actor.tenant_id).active().filter(customer=customer, contact_type=contact_type, is_primary=True).update(is_primary=False, updated_by_id=actor.user_id)

    @staticmethod
    @transaction.atomic
    def create_contact(
        *,
        actor,
        customer_id,
        first_name,
        request=None,
        last_name="",
        company="",
        job_title="",
        email="",
        phone="",
        mobile="",
        fax="",
        contact_type=ContactType.GENERAL,
        is_primary=False,
        receives_notifications=True,
        notes="",
        metadata=None,
    ):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        if not first_name:
            raise SalesValidationError("First name is required.")
        if contact_type not in ContactType.values:
            raise SalesValidationError(f"Invalid contact type '{contact_type}'.")
        CustomerValidationService.validate_contact_details(email=email, phone=phone)
        customer = CustomerContactService._resolve_customer(actor=actor, customer_id=customer_id)
        if is_primary:
            CustomerContactService._unset_primary(actor=actor, customer=customer, contact_type=contact_type)
        contact = CustomerContact.objects.create(
            tenant_id=actor.tenant_id,
            customer=customer,
            contact_type=contact_type,
            first_name=first_name,
            last_name=last_name or "",
            company=company or "",
            job_title=job_title or "",
            email=email or "",
            phone=phone or "",
            mobile=mobile or "",
            fax=fax or "",
            notes=notes or "",
            is_active=True,
            is_primary=is_primary,
            receives_notifications=bool(receives_notifications),
            metadata=metadata or {},
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        SalesAudit.record_customer_contact(contact=contact, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "contact_created"}, request=request)
        return contact

    @staticmethod
    @transaction.atomic
    def update_contact(*, actor, contact, request=None, **fields):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_contact_in_tenant(actor, contact)
        if contact is None:
            raise CustomerContactNotFound("Customer contact is required.")
        before = {field.name: getattr(contact, field.name) for field in contact._meta.concrete_fields}
        if "first_name" in fields:
            if not fields["first_name"]:
                raise SalesValidationError("First name cannot be empty.")
            contact.first_name = fields["first_name"]
        if "last_name" in fields:
            contact.last_name = fields["last_name"] or ""
        if "company" in fields:
            contact.company = fields["company"] or ""
        if "job_title" in fields:
            contact.job_title = fields["job_title"] or ""
        if "email" in fields:
            CustomerValidationService.validate_contact_details(email=fields["email"])
            contact.email = fields["email"] or ""
        if "phone" in fields:
            CustomerValidationService.validate_contact_details(phone=fields["phone"])
            contact.phone = fields["phone"] or ""
        if "mobile" in fields:
            contact.mobile = fields["mobile"] or ""
        if "fax" in fields:
            contact.fax = fields["fax"] or ""
        if "contact_type" in fields:
            if fields["contact_type"] not in ContactType.values:
                raise SalesValidationError(f"Invalid contact type '{fields['contact_type']}'.")
            if fields["contact_type"] != contact.contact_type and contact.is_primary:
                raise SalesValidationError("Change primary flag first before changing contact type.")
            contact.contact_type = fields["contact_type"]
        if "is_primary" in fields:
            if fields["is_primary"] and not contact.is_primary:
                CustomerContactService._unset_primary(actor=actor, customer=contact.customer, contact_type=contact.contact_type)
            contact.is_primary = bool(fields["is_primary"])
        if "is_active" in fields:
            contact.is_active = bool(fields["is_active"])
        if "receives_notifications" in fields:
            contact.receives_notifications = bool(fields["receives_notifications"])
        if "notes" in fields:
            contact.notes = fields["notes"] or ""
        if "metadata" in fields:
            contact.metadata = fields["metadata"] or {}
        contact.updated_by_id = actor.user_id
        contact.save()
        SalesAudit.record_customer_contact(contact=contact, actor=actor.user_id, event_code="sales.customer_updated", before=before, metadata={"action": "contact_updated"}, request=request)
        return contact

    @staticmethod
    @transaction.atomic
    def set_primary_contact(*, actor, contact, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_contact_in_tenant(actor, contact)
        if contact is None:
            raise CustomerContactNotFound("Customer contact is required.")
        CustomerContactService._unset_primary(actor=actor, customer=contact.customer, contact_type=contact.contact_type)
        contact.is_primary = True
        contact.is_active = True
        contact.updated_by_id = actor.user_id
        contact.save(update_fields=["is_primary", "is_active", "updated_by", "updated_at"])
        SalesAudit.record_customer_contact(contact=contact, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "contact_primary_set"}, request=request)
        return contact

    @staticmethod
    @transaction.atomic
    def deactivate_contact(*, actor, contact, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_contact_in_tenant(actor, contact)
        if contact is None:
            raise CustomerContactNotFound("Customer contact is required.")
        contact.is_active = False
        contact.is_primary = False
        contact.updated_by_id = actor.user_id
        contact.save(update_fields=["is_active", "is_primary", "updated_by", "updated_at"])
        SalesAudit.record_customer_contact(contact=contact, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "contact_deactivated"}, request=request)
        return contact

    @staticmethod
    @transaction.atomic
    def delete_contact(*, actor, contact, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_contact_in_tenant(actor, contact)
        if contact is None:
            raise CustomerContactNotFound("Customer contact is required.")
        contact.soft_delete(by=actor.user_id)
        SalesAudit.record_customer_contact(contact=contact, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "contact_deleted"}, request=request)
        return contact