# apps/suppliers/models/supplier.py

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from apps.common.constants import AUDIT_TARGET_TYPE_MAX_LENGTH
from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_CODE_MAX_LENGTH,
    SUPPLIER_COUNTRY_MAX_LENGTH,
    SUPPLIER_CURRENCY_MAX_LENGTH,
    SUPPLIER_DEFAULT_COUNTRY,
    SUPPLIER_DEFAULT_CURRENCY,
    SUPPLIER_DEFAULT_LANGUAGE,
    SUPPLIER_DEFAULT_PAYMENT_TERM,
    SUPPLIER_DEFAULT_RISK_LEVEL,
    SUPPLIER_DEFAULT_STATUS,
    SUPPLIER_DEFAULT_TIMEZONE,
    SUPPLIER_DEFAULT_TYPE,
    SUPPLIER_DESCRIPTION_MAX_LENGTH,
    SUPPLIER_EMAIL_MAX_LENGTH,
    SUPPLIER_LANGUAGE_MAX_LENGTH,
    SUPPLIER_LEGAL_NAME_MAX_LENGTH,
    SUPPLIER_NAME_MAX_LENGTH,
    SUPPLIER_NOTES_MAX_LENGTH,
    SUPPLIER_PHONE_MAX_LENGTH,
    SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH,
    SUPPLIER_SLUG_MAX_LENGTH,
    SUPPLIER_TAX_ID_MAX_LENGTH,
    SUPPLIER_TIMEZONE_MAX_LENGTH,
    SUPPLIER_VAT_NUMBER_MAX_LENGTH,
    SUPPLIER_WEBSITE_MAX_LENGTH,
    SupplierPaymentTerm,
    SupplierRiskLevel,
    SupplierStatus,
    SupplierType,
)
from apps.suppliers.managers.supplier import SupplierManager
from apps.suppliers.validators import (
    normalize_slug,
    validate_supplier_code,
    validate_supplier_country,
    validate_supplier_currency,
    validate_supplier_custom_fields,
    validate_supplier_description,
    validate_supplier_email,
    validate_supplier_language,
    validate_supplier_legal_name,
    validate_supplier_name,
    validate_supplier_notes,
    validate_supplier_phone,
    validate_supplier_registration_number,
    validate_supplier_slug,
    validate_supplier_tags,
    validate_supplier_tax_id,
    validate_supplier_timezone,
    validate_supplier_vat_number,
    validate_supplier_website,
)


class Supplier(TenantScopedModel):
    name = models.CharField(max_length=SUPPLIER_NAME_MAX_LENGTH, db_index=True)
    legal_name = models.CharField(max_length=SUPPLIER_LEGAL_NAME_MAX_LENGTH, blank=True, default="")
    slug = models.SlugField(max_length=SUPPLIER_SLUG_MAX_LENGTH, db_index=True)
    code = models.CharField(max_length=SUPPLIER_CODE_MAX_LENGTH, db_index=True)
    type = models.CharField(max_length=32, choices=SupplierType.choices, default=SUPPLIER_DEFAULT_TYPE, db_index=True)
    status = models.CharField(max_length=32, choices=SupplierStatus.choices, default=SUPPLIER_DEFAULT_STATUS, db_index=True)
    risk_level = models.CharField(max_length=16, choices=SupplierRiskLevel.choices, default=SUPPLIER_DEFAULT_RISK_LEVEL, db_index=True)
    payment_term = models.CharField(max_length=32, choices=SupplierPaymentTerm.choices, default=SUPPLIER_DEFAULT_PAYMENT_TERM, db_index=True)
    email = models.EmailField(max_length=SUPPLIER_EMAIL_MAX_LENGTH, blank=True, default="", db_index=True)
    phone = models.CharField(max_length=SUPPLIER_PHONE_MAX_LENGTH, blank=True, default="", db_index=True)
    website = models.URLField(max_length=SUPPLIER_WEBSITE_MAX_LENGTH, blank=True, default="")
    tax_id = models.CharField(max_length=SUPPLIER_TAX_ID_MAX_LENGTH, blank=True, default="", db_index=True)
    vat_number = models.CharField(max_length=SUPPLIER_VAT_NUMBER_MAX_LENGTH, blank=True, default="", db_index=True)
    registration_number = models.CharField(max_length=SUPPLIER_REGISTRATION_NUMBER_MAX_LENGTH, blank=True, default="")
    currency = models.CharField(max_length=SUPPLIER_CURRENCY_MAX_LENGTH, default=SUPPLIER_DEFAULT_CURRENCY)
    country = models.CharField(max_length=SUPPLIER_COUNTRY_MAX_LENGTH, default=SUPPLIER_DEFAULT_COUNTRY, db_index=True)
    language = models.CharField(max_length=SUPPLIER_LANGUAGE_MAX_LENGTH, default=SUPPLIER_DEFAULT_LANGUAGE)
    timezone = models.CharField(max_length=SUPPLIER_TIMEZONE_MAX_LENGTH, default=SUPPLIER_DEFAULT_TIMEZONE)
    description = models.TextField(max_length=SUPPLIER_DESCRIPTION_MAX_LENGTH, blank=True, default="")
    notes = models.TextField(max_length=SUPPLIER_NOTES_MAX_LENGTH, blank=True, default="")
    tags = models.JSONField(default=list, blank=True)
    categories = models.ManyToManyField("suppliers.SupplierCategory", related_name="suppliers", blank=True)
    capabilities = models.JSONField(default=list, blank=True)
    custom_fields = models.JSONField(default=dict, blank=True)
    credit_limit = models.DecimalField(max_digits=18, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    lead_time_days = models.PositiveIntegerField(null=True, blank=True)
    is_preferred = models.BooleanField(default=False, db_index=True)
    is_blocked_for_procurement = models.BooleanField(default=False, db_index=True)
    blocked_reason = models.TextField(blank=True, default="")
    activated_at = models.DateTimeField(null=True, blank=True)
    blocked_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    external_id = models.CharField(max_length=128, blank=True, default="", db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierManager()

    class Meta:
        db_table = "suppliers_supplier"
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], condition=models.Q(is_deleted=False), name="uniq_supplier_tenant_code_active"),
            models.UniqueConstraint(fields=["tenant", "slug"], condition=models.Q(is_deleted=False), name="uniq_supplier_tenant_slug_active"),
        ]
        indexes = [
            models.Index(fields=["tenant", "status", "is_deleted"]),
            models.Index(fields=["tenant", "type", "is_deleted"]),
            models.Index(fields=["tenant", "risk_level", "is_deleted"]),
            models.Index(fields=["tenant", "is_preferred", "is_deleted"]),
            models.Index(fields=["tenant", "is_blocked_for_procurement", "is_deleted"]),
            models.Index(fields=["tenant", "email"]),
            models.Index(fields=["tenant", "tax_id"]),
            models.Index(fields=["tenant", "vat_number"]),
            models.Index(fields=["tenant", "created_at"]),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def clean(self):
        self.name = validate_supplier_name(self.name)
        self.legal_name = validate_supplier_legal_name(self.legal_name)
        self.code = validate_supplier_code(self.code)
        if not self.slug:
            self.slug = normalize_slug(self.name)
        self.slug = validate_supplier_slug(self.slug)
        if self.email:
            self.email = validate_supplier_email(self.email)
        if self.phone:
            self.phone = validate_supplier_phone(self.phone)
        if self.website:
            self.website = validate_supplier_website(self.website)
        if self.tax_id:
            self.tax_id = validate_supplier_tax_id(self.tax_id)
        if self.vat_number:
            self.vat_number = validate_supplier_vat_number(self.vat_number)
        if self.registration_number:
            self.registration_number = validate_supplier_registration_number(self.registration_number)
        self.currency = validate_supplier_currency(self.currency)
        self.country = validate_supplier_country(self.country)
        self.language = validate_supplier_language(self.language)
        self.timezone = validate_supplier_timezone(self.timezone)
        self.description = validate_supplier_description(self.description)
        self.notes = validate_supplier_notes(self.notes)
        self.tags = validate_supplier_tags(self.tags)
        self.custom_fields = validate_supplier_custom_fields(self.custom_fields)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = normalize_slug(self.name)
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        return self.status == SupplierStatus.ACTIVE and not self.is_deleted

    @property
    def is_blocked(self):
        return self.status == SupplierStatus.BLOCKED or self.is_blocked_for_procurement

    @property
    def is_purchasable(self):
        return self.is_active and not self.is_blocked_for_procurement

    @property
    def is_archived(self):
        return self.status == SupplierStatus.ARCHIVED

    @property
    def display_name(self):
        return self.legal_name or self.name

    @property
    def primary_contact(self):
        return self.contacts.active().primary().first()

    @property
    def primary_billing_address(self):
        from apps.suppliers.constants import SupplierAddressType
        return self.addresses.active().default_for_type(SupplierAddressType.BILLING).first()

    @property
    def primary_bank_account(self):
        return self.bank_accounts.active().primary().first()

    def get_full_display(self):
        return f"{self.code} · {self.display_name}"