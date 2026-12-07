# apps/sales/services/customer/customer_validation.py

from decimal import Decimal

from apps.sales.access.assertions import SalesAssertions
from apps.sales.constants import (
    CustomerStatus,
    CustomerTier,
    CustomerType,
    PaymentTerms,
)
from apps.sales.exceptions import (
    CustomerBlacklisted,
    CustomerCreditExceeded,
    CustomerNotActive,
    SalesValidationError,
)
from apps.sales.validators import (
    validate_currency_code,
    validate_customer_number,
    validate_discount_percent,
    validate_email_address,
    validate_phone_number,
    validate_tags,
    validate_url,
)

__all__ = ["CustomerValidationService"]


class CustomerValidationService:
    @staticmethod
    def validate_customer_number(value):
        if not value:
            raise SalesValidationError("Customer number is required.")
        validate_customer_number(value)

    @staticmethod
    def validate_customer_type(value):
        if value not in CustomerType.values:
            raise SalesValidationError(f"Invalid customer type '{value}'.")

    @staticmethod
    def validate_customer_tier(value):
        if value not in CustomerTier.values:
            raise SalesValidationError(f"Invalid customer tier '{value}'.")

    @staticmethod
    def validate_customer_status(value):
        if value not in CustomerStatus.values:
            raise SalesValidationError(f"Invalid customer status '{value}'.")

    @staticmethod
    def validate_payment_terms(value):
        if value not in PaymentTerms.values:
            raise SalesValidationError(f"Invalid payment terms '{value}'.")

    @staticmethod
    def validate_contact_details(*, email=None, phone=None, website=None):
        if email:
            validate_email_address(email)
        if phone:
            validate_phone_number(phone)
        if website:
            validate_url(website)

    @staticmethod
    def validate_credit_settings(*, credit_limit=None, discount_percent=None, currency=None):
        if credit_limit is not None and Decimal(str(credit_limit)) < 0:
            raise SalesValidationError("Credit limit cannot be negative.")
        if discount_percent is not None:
            validate_discount_percent(discount_percent, max_percent=100)
        if currency:
            validate_currency_code(currency)

    @staticmethod
    def validate_status_transition(*, current, target):
        allowed = {
            CustomerStatus.PROSPECT: {CustomerStatus.ACTIVE, CustomerStatus.INACTIVE, CustomerStatus.SUSPENDED, CustomerStatus.BLACKLISTED},
            CustomerStatus.ACTIVE: {CustomerStatus.INACTIVE, CustomerStatus.SUSPENDED, CustomerStatus.BLACKLISTED},
            CustomerStatus.INACTIVE: {CustomerStatus.ACTIVE, CustomerStatus.SUSPENDED, CustomerStatus.BLACKLISTED},
            CustomerStatus.SUSPENDED: {CustomerStatus.ACTIVE, CustomerStatus.INACTIVE, CustomerStatus.BLACKLISTED},
            CustomerStatus.BLACKLISTED: {CustomerStatus.SUSPENDED, CustomerStatus.INACTIVE},
        }
        if target not in allowed.get(current, set()):
            raise SalesValidationError(f"Illegal customer status transition from '{current}' to '{target}'.")

    @staticmethod
    def validate_tags(tags):
        if tags is not None:
            validate_tags(tags)

    @staticmethod
    def assert_customer_operable(customer):
        if customer is None:
            raise CustomerNotActive("Customer is required.")
        if customer.status == CustomerStatus.BLACKLISTED:
            raise CustomerBlacklisted("Customer is blacklisted.")
        if customer.status != CustomerStatus.ACTIVE:
            raise CustomerNotActive("Customer is not active.")

    @staticmethod
    def assert_credit_available(*, customer, amount):
        if customer is None:
            return
        if amount is None:
            return
        limit = Decimal(str(customer.credit_limit or 0))
        used = Decimal(str(customer.credit_used or 0))
        amount_dec = Decimal(str(amount))
        if amount_dec < 0:
            raise SalesValidationError("Order amount cannot be negative.")
        if limit > 0 and (used + amount_dec) > limit:
            raise CustomerCreditExceeded(
                "Customer credit limit would be exceeded.",
                details={"limit": str(limit), "used": str(used), "requested": str(amount_dec)},
            )

    @staticmethod
    def assert_email_unique_in_tenant(*, tenant_id, email, exclude_pk=None):
        if not email:
            return
        from apps.sales.models import Customer
        qs = Customer.objects.for_tenant(tenant_id).active().filter(email__iexact=email)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        if qs.exists():
            raise SalesValidationError("A customer with this email already exists.")

    @staticmethod
    def assert_customer_number_unique_in_tenant(*, tenant_id, customer_number, exclude_pk=None):
        if not customer_number:
            raise SalesValidationError("Customer number is required.")
        from apps.sales.models import Customer
        qs = Customer.all_objects.for_tenant(tenant_id).filter(customer_number=customer_number)
        if exclude_pk is not None:
            qs = qs.exclude(pk=exclude_pk)
        if qs.exists():
            raise SalesValidationError("A customer with this customer number already exists.")

    @staticmethod
    def assert_actor_can_blacklist(actor):
        SalesAssertions.assert_policy(actor, "sales.customer.blacklist")

    @staticmethod
    def assert_actor_can_view(actor):
        SalesAssertions.assert_policy(actor, "sales.customer.view")

    @staticmethod
    def assert_actor_can_edit(actor):
        SalesAssertions.assert_policy(actor, "sales.customer.edit")