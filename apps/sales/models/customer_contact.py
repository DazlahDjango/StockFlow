# apps/sales/models/customer_contact.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.sales.constants import (
    SALES_CONTACT_NAME_MAX_LENGTH,
    SALES_EMAIL_MAX_LENGTH,
    SALES_PHONE_MAX_LENGTH,
    ContactType,
)
from apps.sales.managers.customer_contact import CustomerContactManager


class CustomerContact(TenantScopedModel):
    customer = models.ForeignKey("sales.Customer", on_delete=models.CASCADE, related_name="contacts", db_index=True)
    contact_type = models.CharField(max_length=16, choices=ContactType.choices, default=ContactType.GENERAL, db_index=True)
    first_name = models.CharField(max_length=SALES_CONTACT_NAME_MAX_LENGTH)
    last_name = models.CharField(max_length=SALES_CONTACT_NAME_MAX_LENGTH, blank=True, default="")
    company = models.CharField(max_length=255, blank=True, default="")
    job_title = models.CharField(max_length=128, blank=True, default="")
    email = models.EmailField(max_length=SALES_EMAIL_MAX_LENGTH, blank=True, default="", db_index=True)
    phone = models.CharField(max_length=SALES_PHONE_MAX_LENGTH, blank=True, default="")
    mobile = models.CharField(max_length=SALES_PHONE_MAX_LENGTH, blank=True, default="")
    fax = models.CharField(max_length=SALES_PHONE_MAX_LENGTH, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    receives_notifications = models.BooleanField(default=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = CustomerContactManager()

    class Meta:
        db_table = "sales_customer_contact"
        ordering = ["contact_type", "last_name", "first_name"]
        indexes = [
            models.Index(fields=["tenant", "customer"]),
            models.Index(fields=["tenant", "email"]),
            models.Index(fields=["tenant", "contact_type"]),
            models.Index(fields=["tenant", "is_active"]),
        ]

    def __str__(self):
        return f"{self.customer_id}:{self.first_name} {self.last_name}".strip()