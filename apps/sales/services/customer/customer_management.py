# apps/sales/services/customer/customer_management.py

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from apps.sales.access.assertions import SalesAssertions
from apps.sales.access.policies import SalesPolicyCode
from apps.sales.constants import (
    CustomerStatus,
    CustomerTier,
    CustomerType,
    PaymentTerms,
    SalesEventType,
)
from apps.sales.exceptions import (
    CustomerNotFound,
    SalesValidationError,
)
from apps.sales.models import Customer
from apps.sales.services.customer.customer_validation import CustomerValidationService
from apps.sales.services.order.order_sequence import OrderSequenceService
from apps.sales.services.sales_audit.sales_audit import SalesAudit

__all__ = ["CustomerManagementService"]


class CustomerManagementService:
    @staticmethod
    @transaction.atomic
    def create_customer(
        *,
        actor,
        name,
        request=None,
        email=None,
        phone=None,
        website=None,
        customer_type=None,
        tier=None,
        payment_terms=None,
        currency="USD",
        credit_limit=None,
        discount_percent=None,
        tax_identifier=None,
        registration_number=None,
        company_name=None,
        sales_rep_id=None,
        parent_customer_id=None,
        external_reference=None,
        notes=None,
        tags=None,
        metadata=None,
        customer_number=None,
    ):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_CREATE)
        if not name:
            raise SalesValidationError("Customer name is required.")

        CustomerValidationService.validate_customer_type(customer_type or CustomerType.INDIVIDUAL)
        CustomerValidationService.validate_customer_tier(tier or CustomerTier.STANDARD)
        CustomerValidationService.validate_payment_terms(payment_terms or PaymentTerms.NET_30)
        CustomerValidationService.validate_contact_details(email=email, phone=phone, website=website)
        CustomerValidationService.validate_credit_settings(credit_limit=credit_limit, discount_percent=discount_percent, currency=currency)
        CustomerValidationService.validate_tags(tags)
        CustomerValidationService.assert_email_unique_in_tenant(tenant_id=actor.tenant_id, email=email)

        resolved_number = customer_number or OrderSequenceService.next_customer_number(tenant=actor.tenant_id)
        CustomerValidationService.assert_customer_number_unique_in_tenant(tenant_id=actor.tenant_id, customer_number=resolved_number)

        parent = None
        if parent_customer_id is not None:
            parent = Customer.objects.for_tenant(actor.tenant_id).active().filter(pk=parent_customer_id).first()
            if parent is None:
                raise CustomerNotFound("Parent customer not found.")

        customer = Customer.objects.create(
            tenant_id=actor.tenant_id,
            customer_number=resolved_number,
            external_reference=external_reference or "",
            name=name,
            company_name=company_name or "",
            customer_type=customer_type or CustomerType.INDIVIDUAL,
            tier=tier or CustomerTier.STANDARD,
            status=CustomerStatus.ACTIVE,
            email=email or "",
            phone=phone or "",
            website=website or "",
            tax_identifier=tax_identifier or "",
            registration_number=registration_number or "",
            payment_terms=payment_terms or PaymentTerms.NET_30,
            currency=currency,
            credit_limit=credit_limit or Decimal("0"),
            credit_used=Decimal("0"),
            discount_percent=discount_percent or Decimal("0"),
            sales_rep_id=sales_rep_id,
            parent_customer=parent,
            notes=notes or "",
            tags=tags or [],
            metadata=metadata or {},
            created_by_id=actor.user_id,
            updated_by_id=actor.user_id,
        )
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_created", request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def update_customer(*, actor, customer, request=None, **fields):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")

        before = {field.name: getattr(customer, field.name) for field in customer._meta.concrete_fields}

        if "email" in fields:
            CustomerValidationService.assert_email_unique_in_tenant(tenant_id=actor.tenant_id, email=fields["email"], exclude_pk=customer.pk)
            customer.email = fields["email"] or ""
        if "phone" in fields:
            customer.phone = fields["phone"] or ""
        if "website" in fields:
            customer.website = fields["website"] or ""
        if "name" in fields:
            if not fields["name"]:
                raise SalesValidationError("Customer name cannot be empty.")
            customer.name = fields["name"]
        if "company_name" in fields:
            customer.company_name = fields["company_name"] or ""
        if "customer_type" in fields:
            CustomerValidationService.validate_customer_type(fields["customer_type"])
            customer.customer_type = fields["customer_type"]
        if "tier" in fields:
            CustomerValidationService.validate_customer_tier(fields["tier"])
            customer.tier = fields["tier"]
        if "payment_terms" in fields:
            CustomerValidationService.validate_payment_terms(fields["payment_terms"])
            customer.payment_terms = fields["payment_terms"]
        if "currency" in fields:
            CustomerValidationService.validate_credit_settings(currency=fields["currency"])
            customer.currency = fields["currency"]
        if "credit_limit" in fields:
            CustomerValidationService.validate_credit_settings(credit_limit=fields["credit_limit"])
            customer.credit_limit = fields["credit_limit"] or Decimal("0")
        if "discount_percent" in fields:
            CustomerValidationService.validate_credit_settings(discount_percent=fields["discount_percent"])
            customer.discount_percent = fields["discount_percent"] or Decimal("0")
        if "sales_rep_id" in fields:
            customer.sales_rep_id = fields["sales_rep_id"]
        if "tax_identifier" in fields:
            customer.tax_identifier = fields["tax_identifier"] or ""
        if "registration_number" in fields:
            customer.registration_number = fields["registration_number"] or ""
        if "notes" in fields:
            customer.notes = fields["notes"] or ""
        if "tags" in fields:
            CustomerValidationService.validate_tags(fields["tags"])
            customer.tags = fields["tags"] or []
        if "metadata" in fields:
            customer.metadata = fields["metadata"] or {}
        if "external_reference" in fields:
            customer.external_reference = fields["external_reference"] or ""

        CustomerValidationService.validate_contact_details(email=customer.email, phone=customer.phone, website=customer.website)
        customer.updated_by_id = actor.user_id
        customer.save()
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_updated", before=before, request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def change_status(*, actor, customer, target_status, request=None, reason=""):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        CustomerValidationService.validate_customer_status(target_status)
        CustomerValidationService.validate_status_transition(current=customer.status, target=target_status)
        before = customer.status
        customer.status = target_status
        customer.updated_by_id = actor.user_id
        customer.save(update_fields=["status", "updated_by", "updated_at"])
        SalesAudit.record_customer(
            customer=customer,
            actor=actor.user_id,
            event_code="sales.customer_updated",
            metadata={"previous_status": before, "new_status": target_status, "reason": reason or ""},
            request=request,
        )
        return customer

    @staticmethod
    @transaction.atomic
    def blacklist_customer(*, actor, customer, reason, request=None):
        CustomerValidationService.assert_actor_can_blacklist(actor)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        if not reason:
            raise SalesValidationError("A blacklist reason is required.")
        customer.status = CustomerStatus.BLACKLISTED
        customer.blacklisted_reason = reason
        customer.blacklisted_at = timezone.now()
        customer.blacklisted_by_id = actor.user_id
        customer.updated_by_id = actor.user_id
        customer.save(update_fields=["status", "blacklisted_reason", "blacklisted_at", "blacklisted_by", "updated_by", "updated_at"])
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_updated", metadata={"blacklist_reason": reason}, request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def unblacklist_customer(*, actor, customer, request=None):
        CustomerValidationService.assert_actor_can_blacklist(actor)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        if customer.status != CustomerStatus.BLACKLISTED:
            raise SalesValidationError("Customer is not blacklisted.")
        customer.status = CustomerStatus.SUSPENDED
        customer.blacklisted_reason = ""
        customer.blacklisted_at = None
        customer.blacklisted_by_id = None
        customer.updated_by_id = actor.user_id
        customer.save(update_fields=["status", "blacklisted_reason", "blacklisted_at", "blacklisted_by", "updated_by", "updated_at"])
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "unblacklisted"}, request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def soft_delete_customer(*, actor, customer, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_DELETE)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        if customer.orders.active().exists():
            raise SalesValidationError("Cannot delete a customer with existing orders.")
        customer.soft_delete(by=actor.user_id)
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "soft_deleted"}, request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def restore_customer(*, actor, customer, request=None):
        SalesAssertions.assert_policy(actor, SalesPolicyCode.CUSTOMER_EDIT)
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        customer.restore()
        customer.updated_by_id = actor.user_id
        customer.save(update_fields=["updated_by", "updated_at"])
        SalesAudit.record_customer(customer=customer, actor=actor.user_id, event_code="sales.customer_updated", metadata={"action": "restored"}, request=request)
        return customer

    @staticmethod
    @transaction.atomic
    def adjust_credit_used(*, actor, customer, delta, request=None):
        SalesAssertions.assert_customer_in_tenant(actor, customer)
        if customer is None:
            raise CustomerNotFound("Customer is required.")
        delta_dec = Decimal(str(delta))
        new_used = Decimal(str(customer.credit_used or 0)) + delta_dec
        if new_used < 0:
            new_used = Decimal("0")
        customer.credit_used = new_used
        customer.updated_by_id = actor.user_id
        customer.save(update_fields=["credit_used", "updated_by", "updated_at"])
        SalesAudit.record_customer(
            customer=customer,
            actor=actor.user_id,
            event_code="sales.customer_updated",
            metadata={"credit_delta": str(delta_dec), "credit_used": str(new_used)},
            request=request,
        )
        return customer

    @staticmethod
    @transaction.atomic
    def record_order_metrics(*, customer, order_amount=None, occurred_at=None):
        if customer is None:
            return
        now = occurred_at or timezone.now()
        if customer.first_order_at is None:
            customer.first_order_at = now
        customer.last_order_at = now
        customer.save(update_fields=["first_order_at", "last_order_at", "updated_at"])
        if order_amount is not None:
            CustomerManagementService.adjust_credit_used(actor=None, customer=customer, delta=order_amount, request=None)
        return customer