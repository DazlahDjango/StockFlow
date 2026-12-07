# apps/suppliers/models/supplier_bank_account.py

from django.db import models

from apps.common.models.tenant_scoped import TenantScopedModel
from apps.suppliers.constants import (
    SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH,
    SUPPLIER_BANK_BRANCH_MAX_LENGTH,
    SUPPLIER_BANK_CURRENCY_MAX_LENGTH,
    SUPPLIER_BANK_IBAN_MAX_LENGTH,
    SUPPLIER_BANK_NAME_MAX_LENGTH,
    SUPPLIER_BANK_ROUTING_MAX_LENGTH,
    SUPPLIER_BANK_SWIFT_MAX_LENGTH,
    SupplierBankAccountType,
)
from apps.suppliers.managers.supplier_bank_account import SupplierBankAccountManager
from apps.suppliers.validators import (
    mask_sensitive_value,
    validate_bank_account_holder,
    validate_bank_account_name,
    validate_bank_account_number,
    validate_bank_branch,
    validate_bank_currency,
    validate_bank_iban,
    validate_bank_name,
    validate_bank_routing,
    validate_bank_swift,
)


class SupplierBankAccount(TenantScopedModel):
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.CASCADE, related_name="bank_accounts", db_index=True)
    account_type = models.CharField(max_length=32, choices=SupplierBankAccountType.choices, default=SupplierBankAccountType.BANK, db_index=True)
    account_name = models.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NAME_MAX_LENGTH)
    account_holder = models.CharField(max_length=SUPPLIER_BANK_ACCOUNT_HOLDER_MAX_LENGTH)
    account_number = models.CharField(max_length=SUPPLIER_BANK_ACCOUNT_NUMBER_MAX_LENGTH)
    bank_name = models.CharField(max_length=SUPPLIER_BANK_NAME_MAX_LENGTH, blank=True, default="")
    branch = models.CharField(max_length=SUPPLIER_BANK_BRANCH_MAX_LENGTH, blank=True, default="")
    swift = models.CharField(max_length=SUPPLIER_BANK_SWIFT_MAX_LENGTH, blank=True, default="")
    iban = models.CharField(max_length=SUPPLIER_BANK_IBAN_MAX_LENGTH, blank=True, default="")
    routing = models.CharField(max_length=SUPPLIER_BANK_ROUTING_MAX_LENGTH, blank=True, default="")
    currency = models.CharField(max_length=SUPPLIER_BANK_CURRENCY_MAX_LENGTH, db_index=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    is_verified = models.BooleanField(default=False, db_index=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey("accounts.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    metadata = models.JSONField(default=dict, blank=True)

    objects = SupplierBankAccountManager()

    class Meta:
        db_table = "suppliers_supplier_bank_account"
        verbose_name = "Supplier Bank Account"
        verbose_name_plural = "Supplier Bank Accounts"
        ordering = ["-is_primary", "-is_verified", "account_name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "supplier"], condition=models.Q(is_primary=True, is_deleted=False), name="uniq_supplier_primary_bank_account"),
        ]
        indexes = [
            models.Index(fields=["tenant", "supplier", "is_deleted"]),
            models.Index(fields=["tenant", "is_verified"]),
        ]

    def __str__(self):
        return f"{self.account_name} ({self.masked_number})"

    def clean(self):
        self.account_name = validate_bank_account_name(self.account_name)
        self.account_holder = validate_bank_account_holder(self.account_holder)
        self.account_number = validate_bank_account_number(self.account_number)
        self.bank_name = validate_bank_name(self.bank_name)
        self.branch = validate_bank_branch(self.branch)
        self.swift = validate_bank_swift(self.swift)
        self.iban = validate_bank_iban(self.iban)
        self.routing = validate_bank_routing(self.routing)
        self.currency = validate_bank_currency(self.currency)

    @property
    def masked_number(self):
        return mask_sensitive_value(self.account_number)

    @property
    def masked_iban(self):
        if not self.iban:
            return ""
        return mask_sensitive_value(self.iban, visible=6)