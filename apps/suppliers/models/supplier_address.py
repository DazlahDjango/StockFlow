# apps/suppliers/models/supplier_address.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_ADDRESS_CITY_MAX_LENGTH,
    SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH,
    SUPPLIER_ADDRESS_LABEL_MAX_LENGTH,
    SUPPLIER_ADDRESS_LINE_MAX_LENGTH,
    SUPPLIER_ADDRESS_PHONE_MAX_LENGTH,
    SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH,
    SUPPLIER_ADDRESS_STATE_MAX_LENGTH,
    SupplierAddressType,
)
from apps.suppliers.managers.supplier_address import SupplierAddressManager
from apps.suppliers.validators import (
    validate_address_city,
    validate_address_country,
    validate_address_label,
    validate_address_line,
    validate_address_phone,
    validate_address_postal_code,
    validate_address_state,
)


class SupplierAddress(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.CASCADE, related_name="addresses", db_index=True)
    address_type = models.CharField(max_length=32, choices=SupplierAddressType.choices, default=SupplierAddressType.BILLING, db_index=True)
    label = models.CharField(max_length=SUPPLIER_ADDRESS_LABEL_MAX_LENGTH, blank=True, default="")
    line1 = models.CharField(max_length=SUPPLIER_ADDRESS_LINE_MAX_LENGTH)
    line2 = models.CharField(max_length=SUPPLIER_ADDRESS_LINE_MAX_LENGTH, blank=True, default="")
    city = models.CharField(max_length=SUPPLIER_ADDRESS_CITY_MAX_LENGTH)
    state = models.CharField(max_length=SUPPLIER_ADDRESS_STATE_MAX_LENGTH, blank=True, default="")
    postal_code = models.CharField(max_length=SUPPLIER_ADDRESS_POSTAL_CODE_MAX_LENGTH, blank=True, default="")
    country = models.CharField(max_length=SUPPLIER_ADDRESS_COUNTRY_MAX_LENGTH, db_index=True)
    phone = models.CharField(max_length=SUPPLIER_ADDRESS_PHONE_MAX_LENGTH, blank=True, default="")
    is_default = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierAddressManager()

    class Meta:
        db_table = "suppliers_supplier_address"
        verbose_name = "Supplier Address"
        verbose_name_plural = "Supplier Addresses"
        ordering = ["-is_default", "address_type"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "supplier", "address_type"], condition=models.Q(is_default=True, is_deleted=False), name="uniq_supplier_default_address_per_type"),
        ]
        indexes = [
            models.Index(fields=["tenant", "supplier", "is_deleted"]),
            models.Index(fields=["tenant", "supplier", "address_type", "is_deleted"]),
            models.Index(fields=["tenant", "country"]),
        ]

    def __str__(self):
        return f"{self.address_type} - {self.city}, {self.country}"

    def clean(self):
        self.label = validate_address_label(self.label)
        self.line1 = validate_address_line(self.line1)
        self.line2 = validate_address_line(self.line2) if self.line2 else ""
        self.city = validate_address_city(self.city)
        self.state = validate_address_state(self.state)
        self.postal_code = validate_address_postal_code(self.postal_code)
        self.country = validate_address_country(self.country)
        if self.phone:
            self.phone = validate_address_phone(self.phone)

    @property
    def formatted(self):
        parts = [self.line1, self.line2, self.city, self.state, self.postal_code, self.country]
        return ", ".join([p for p in parts if p])