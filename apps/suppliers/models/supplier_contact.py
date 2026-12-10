# apps/suppliers/models/supplier_contact.py

from django.db.models import constraints
from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH,
    SUPPLIER_CONTACT_EMAIL_MAX_LENGTH,
    SUPPLIER_CONTACT_MOBILE_MAX_LENGTH,
    SUPPLIER_CONTACT_NAME_MAX_LENGTH,
    SUPPLIER_CONTACT_NOTES_MAX_LENGTH,
    SUPPLIER_CONTACT_PHONE_MAX_LENGTH,
    SUPPLIER_CONTACT_TITLE_MAX_LENGTH,
    SupplierContactRole,
)
from apps.suppliers.managers.supplier_contact import SupplierContactManager
from apps.suppliers.validators import (
    validate_contact_department,
    validate_contact_name,
    validate_contact_notes,
    validate_contact_phone,
    validate_contact_title,
    validate_supplier_contact_email,
    validate_supplier_mobile,
)


class SupplierContact(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.CASCADE, related_name="contacts", db_index=True)
    name = models.CharField(max_length=SUPPLIER_CONTACT_NAME_MAX_LENGTH, db_index=True)
    title = models.CharField(max_length=SUPPLIER_CONTACT_TITLE_MAX_LENGTH, blank=True, default="")
    department = models.CharField(max_length=SUPPLIER_CONTACT_DEPARTMENT_MAX_LENGTH, blank=True, default="")
    role = models.CharField(max_length=32, choices=SupplierContactRole.choices, default=SupplierContactRole.OTHER, db_index=True)
    email = models.EmailField(max_length=SUPPLIER_CONTACT_EMAIL_MAX_LENGTH, blank=True, default="", db_index=True)
    phone = models.CharField(max_length=SUPPLIER_CONTACT_PHONE_MAX_LENGTH, blank=True, default="")
    mobile = models.CharField(max_length=SUPPLIER_CONTACT_MOBILE_MAX_LENGTH, blank=True, default="")
    notes = models.TextField(max_length=SUPPLIER_CONTACT_NOTES_MAX_LENGTH, blank=True, default="")
    is_primary = models.BooleanField(default=False, db_index=True)
    receives_notifications = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierContactManager()

    class Meta:
        db_table = "suppliers_supplier_contact"
        verbose_name = "Supplier Contact"
        verbose_name_plural = "Supplier Contacts"
        ordering = ["-is_primary", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "supplier"],
                condition=models.Q(is_primary=True, is_deleted=False),
                name="uniq_supplier_primary_contact",
            )
        ]
        indexes = [
            models.Index(fields=["tenant", "supplier", "is_deleted"]),
            models.Index(fields=["tenant", "supplier", "is_primary", "is_deleted"]),
            models.Index(fields=["tenant", "email"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.supplier_id})"

    def clean(self):
        self.name = validate_contact_name(self.name)
        self.title = validate_contact_title(self.title)
        self.department = validate_contact_department(self.department)
        if self.email:
            self.email = validate_supplier_contact_email(self.email)
        if self.phone:
            self.phone = validate_contact_phone(self.phone)
        if self.mobile:
            self.mobile = validate_supplier_mobile(self.mobile)
        self.notes = validate_contact_notes(self.notes)

    @property
    def display_name(self):
        if self.title:
            return f"{self.name} ({self.title})"
        return self.name