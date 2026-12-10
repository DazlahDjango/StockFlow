# apps/sales/models/customer.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_CUSTOMER_NAME_MAX_LENGTH,
    SALES_CUSTOMER_NUMBER_MAX_LENGTH,
    SALES_EMAIL_MAX_LENGTH,
    SALES_PHONE_MAX_LENGTH,
    SALES_REFERENCE_MAX_LENGTH,
    CustomerStatus,
    CustomerTier,
    CustomerType,
    PaymentTerms,
)
from apps.sales.managers.customer import CustomerManager
from apps.sales.managers.base import SalesManager
from apps.sales.querysets.customer import CustomerQuerySet


class CustomerAllObjectsManager(SalesManager.from_queryset(CustomerQuerySet)):
    pass


class Customer(TenantScopedModel):
    customer_number = models.CharField(max_length=SALES_CUSTOMER_NUMBER_MAX_LENGTH, db_index=True)
    external_reference = models.CharField(max_length=SALES_REFERENCE_MAX_LENGTH, blank=True, default="", db_index=True)
    name = models.CharField(max_length=SALES_CUSTOMER_NAME_MAX_LENGTH)
    company_name = models.CharField(max_length=SALES_CUSTOMER_NAME_MAX_LENGTH, blank=True, default="")
    customer_type = models.CharField(max_length=16, choices=CustomerType.choices, default=CustomerType.INDIVIDUAL, db_index=True)
    tier = models.CharField(max_length=16, choices=CustomerTier.choices, default=CustomerTier.STANDARD, db_index=True)
    status = models.CharField(max_length=16, choices=CustomerStatus.choices, default=CustomerStatus.ACTIVE, db_index=True)
    email = models.EmailField(max_length=SALES_EMAIL_MAX_LENGTH, blank=True, default="", db_index=True)
    phone = models.CharField(max_length=SALES_PHONE_MAX_LENGTH, blank=True, default="", db_index=True)
    website = models.CharField(max_length=SALES_REFERENCE_MAX_LENGTH, blank=True, default="")
    tax_identifier = models.CharField(max_length=64, blank=True, default="")
    registration_number = models.CharField(max_length=64, blank=True, default="")
    payment_terms = models.CharField(max_length=32, choices=PaymentTerms.choices, default=PaymentTerms.NET_30)
    currency = models.CharField(max_length=3, default="USD")
    credit_limit = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    credit_used = models.DecimalField(max_digits=18, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    sales_rep = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    parent_customer = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children")
    notes = models.TextField(blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    blacklisted_reason = models.CharField(max_length=500, blank=True, default="")
    blacklisted_at = models.DateTimeField(null=True, blank=True)
    blacklisted_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    first_order_at = models.DateTimeField(null=True, blank=True)
    last_order_at = models.DateTimeField(null=True, blank=True)

    objects = CustomerManager()
    all_objects = CustomerAllObjectsManager()

    class Meta:
        db_table = "sales_customer"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "customer_number"], condition=models.Q(is_deleted=False), name="uniq_sales_customer_number_tenant"),
        ]
        indexes = [
            models.Index(fields=["tenant", "customer_number"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["tenant", "email"]),
            models.Index(fields=["tenant", "tier"]),
            models.Index(fields=["tenant", "customer_type"]),
        ]

    def __str__(self):
        return f"{self.customer_number}:{self.name}"