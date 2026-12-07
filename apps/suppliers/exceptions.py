# apps/suppliers/exceptions.py

from apps.common.exceptions import BusinessRuleViolation, ConflictError, DomainError, InvalidStateTransition, PermissionDeniedError, ResourceNotFound

__all__ = [
    "SupplierDomainError",
    "SupplierPermissionDenied",
    "SupplierScopeDenied",
    "SupplierSensitiveAccessDenied",
    "SupplierNotFoundError",
    "SupplierCodeConflictError",
    "SupplierNameConflictError",
    "SupplierSlugConflictError",
    "SupplierAlreadyExistsError",
    "SupplierStateTransitionError",
    "SupplierInactiveError",
    "SupplierBlockedError",
    "SupplierArchivedError",
    "SupplierDeletedError",
    "SupplierNotPurchasableError",
    "SupplierDeleteProtectedError",
    "SupplierRestoreConflictError",
    "SupplierQuotaExceededError",
    "SupplierValidationError",
    "SupplierContactDomainError",
    "SupplierContactNotFoundError",
    "SupplierContactConflictError",
    "SupplierContactPrimaryConflictError",
    "SupplierContactDeleteProtectedError",
    "SupplierAddressDomainError",
    "SupplierAddressNotFoundError",
    "SupplierAddressConflictError",
    "SupplierAddressDefaultConflictError",
    "SupplierDocumentDomainError",
    "SupplierDocumentNotFoundError",
    "SupplierDocumentConflictError",
    "SupplierDocumentUploadRejectedError",
    "SupplierDocumentStateTransitionError",
    "SupplierDocumentExpiredError",
    "SupplierDocumentDeleteProtectedError",
    "SupplierCategoryDomainError",
    "SupplierCategoryNotFoundError",
    "SupplierCategoryConflictError",
    "SupplierCategorySlugConflictError",
    "SupplierCategoryHierarchyError",
    "SupplierCategoryDeleteProtectedError",
    "SupplierBankAccountDomainError",
    "SupplierBankAccountNotFoundError",
    "SupplierBankAccountConflictError",
    "SupplierBankAccountPrimaryConflictError",
    "SupplierBankAccountVerificationError",
    "SupplierBankAccountSensitiveAccessDenied",
    "SupplierNoteDomainError",
    "SupplierNoteNotFoundError",
    "SupplierNoteConflictError",
    "SupplierNoteVisibilityDenied",
    "SupplierSettingDomainError",
    "SupplierSettingNotFoundError",
    "SupplierSettingConflictError",
    "SupplierQuotaDomainError",
    "SupplierQuotaNotFoundError",
    "SupplierQuotaConflictError",
    "SupplierImportError",
    "SupplierExportError",
]


class SupplierDomainError(DomainError):
    code = "supplier_domain_error"
    default_message = "Supplier domain error."


class SupplierPermissionDenied(SupplierDomainError, PermissionDeniedError):
    code = "supplier_permission_denied"
    default_message = "You do not have permission to perform this supplier action."


class SupplierScopeDenied(SupplierPermissionDenied):
    code = "supplier_scope_denied"
    default_message = "You are not scoped to the target supplier resource."


class SupplierSensitiveAccessDenied(SupplierPermissionDenied):
    code = "supplier_sensitive_access_denied"
    default_message = "You do not have permission to access sensitive supplier data."


class SupplierNotFoundError(SupplierDomainError, ResourceNotFound):
    code = "supplier_not_found"
    default_message = "Supplier not found."


class SupplierCodeConflictError(SupplierDomainError, ConflictError):
    code = "supplier_code_conflict"
    default_message = "A supplier with this code already exists for this tenant."


class SupplierNameConflictError(SupplierDomainError, ConflictError):
    code = "supplier_name_conflict"
    default_message = "A supplier with this name already exists for this tenant."


class SupplierSlugConflictError(SupplierDomainError, ConflictError):
    code = "supplier_slug_conflict"
    default_message = "A supplier with this slug already exists for this tenant."


class SupplierAlreadyExistsError(SupplierDomainError, ConflictError):
    code = "supplier_already_exists"
    default_message = "Supplier already exists."


class SupplierStateTransitionError(SupplierDomainError, InvalidStateTransition):
    code = "supplier_state_transition_invalid"
    default_message = "Invalid supplier state transition."


class SupplierInactiveError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_inactive"
    default_message = "Supplier is not active."


class SupplierBlockedError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_blocked"
    default_message = "Supplier is blocked."


class SupplierArchivedError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_archived"
    default_message = "Supplier is archived."


class SupplierDeletedError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_deleted"
    default_message = "Supplier is deleted."


class SupplierNotPurchasableError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_not_purchasable"
    default_message = "Supplier cannot be used for procurement in its current state."


class SupplierDeleteProtectedError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_delete_protected"
    default_message = "Supplier cannot be deleted while dependent records exist."


class SupplierRestoreConflictError(SupplierDomainError, ConflictError):
    code = "supplier_restore_conflict"
    default_message = "Supplier cannot be restored due to a conflicting active record."


class SupplierQuotaExceededError(SupplierDomainError, ConflictError):
    code = "supplier_quota_exceeded"
    default_message = "A supplier quota has been exceeded."


class SupplierValidationError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_validation_error"
    default_message = "Supplier data is invalid."


class SupplierContactDomainError(SupplierDomainError):
    code = "supplier_contact_domain_error"
    default_message = "Supplier contact domain error."


class SupplierContactNotFoundError(SupplierContactDomainError, ResourceNotFound):
    code = "supplier_contact_not_found"
    default_message = "Supplier contact not found."


class SupplierContactConflictError(SupplierContactDomainError, ConflictError):
    code = "supplier_contact_conflict"
    default_message = "Supplier contact conflicts with an existing record."


class SupplierContactPrimaryConflictError(SupplierContactConflictError):
    code = "supplier_contact_primary_conflict"
    default_message = "A primary contact already exists for this supplier."


class SupplierContactDeleteProtectedError(SupplierContactDomainError, BusinessRuleViolation):
    code = "supplier_contact_delete_protected"
    default_message = "Supplier contact cannot be deleted while referenced."


class SupplierAddressDomainError(SupplierDomainError):
    code = "supplier_address_domain_error"
    default_message = "Supplier address domain error."


class SupplierAddressNotFoundError(SupplierAddressDomainError, ResourceNotFound):
    code = "supplier_address_not_found"
    default_message = "Supplier address not found."


class SupplierAddressConflictError(SupplierAddressDomainError, ConflictError):
    code = "supplier_address_conflict"
    default_message = "Supplier address conflicts with an existing record."


class SupplierAddressDefaultConflictError(SupplierAddressConflictError):
    code = "supplier_address_default_conflict"
    default_message = "A default address of this type already exists for the supplier."


class SupplierDocumentDomainError(SupplierDomainError):
    code = "supplier_document_domain_error"
    default_message = "Supplier document domain error."


class SupplierDocumentNotFoundError(SupplierDocumentDomainError, ResourceNotFound):
    code = "supplier_document_not_found"
    default_message = "Supplier document not found."


class SupplierDocumentConflictError(SupplierDocumentDomainError, ConflictError):
    code = "supplier_document_conflict"
    default_message = "Supplier document conflicts with an existing record."


class SupplierDocumentUploadRejectedError(SupplierDocumentDomainError, BusinessRuleViolation):
    code = "supplier_document_upload_rejected"
    default_message = "Supplier document upload was rejected."


class SupplierDocumentStateTransitionError(SupplierDocumentDomainError, InvalidStateTransition):
    code = "supplier_document_state_transition_invalid"
    default_message = "Invalid supplier document state transition."


class SupplierDocumentExpiredError(SupplierDocumentDomainError, BusinessRuleViolation):
    code = "supplier_document_expired"
    default_message = "Supplier document has expired."


class SupplierDocumentDeleteProtectedError(SupplierDocumentDomainError, BusinessRuleViolation):
    code = "supplier_document_delete_protected"
    default_message = "Supplier document cannot be deleted while referenced."


class SupplierCategoryDomainError(SupplierDomainError):
    code = "supplier_category_domain_error"
    default_message = "Supplier category domain error."


class SupplierCategoryNotFoundError(SupplierCategoryDomainError, ResourceNotFound):
    code = "supplier_category_not_found"
    default_message = "Supplier category not found."


class SupplierCategoryConflictError(SupplierCategoryDomainError, ConflictError):
    code = "supplier_category_conflict"
    default_message = "Supplier category conflicts with an existing record."


class SupplierCategorySlugConflictError(SupplierCategoryConflictError):
    code = "supplier_category_slug_conflict"
    default_message = "A supplier category with this slug already exists for this tenant."


class SupplierCategoryHierarchyError(SupplierCategoryDomainError, BusinessRuleViolation):
    code = "supplier_category_hierarchy_invalid"
    default_message = "Invalid supplier category hierarchy operation."


class SupplierCategoryDeleteProtectedError(SupplierCategoryDomainError, BusinessRuleViolation):
    code = "supplier_category_delete_protected"
    default_message = "Supplier category cannot be deleted while referenced by suppliers or children."


class SupplierBankAccountDomainError(SupplierDomainError):
    code = "supplier_bank_account_domain_error"
    default_message = "Supplier bank account domain error."


class SupplierBankAccountNotFoundError(SupplierBankAccountDomainError, ResourceNotFound):
    code = "supplier_bank_account_not_found"
    default_message = "Supplier bank account not found."


class SupplierBankAccountConflictError(SupplierBankAccountDomainError, ConflictError):
    code = "supplier_bank_account_conflict"
    default_message = "Supplier bank account conflicts with an existing record."


class SupplierBankAccountPrimaryConflictError(SupplierBankAccountConflictError):
    code = "supplier_bank_account_primary_conflict"
    default_message = "A primary bank account already exists for this supplier."


class SupplierBankAccountVerificationError(SupplierBankAccountDomainError, BusinessRuleViolation):
    code = "supplier_bank_account_verification_error"
    default_message = "Supplier bank account verification failed."


class SupplierBankAccountSensitiveAccessDenied(SupplierPermissionDenied):
    code = "supplier_bank_account_sensitive_access_denied"
    default_message = "You do not have permission to access sensitive bank account data."


class SupplierNoteDomainError(SupplierDomainError):
    code = "supplier_note_domain_error"
    default_message = "Supplier note domain error."


class SupplierNoteNotFoundError(SupplierNoteDomainError, ResourceNotFound):
    code = "supplier_note_not_found"
    default_message = "Supplier note not found."


class SupplierNoteConflictError(SupplierNoteDomainError, ConflictError):
    code = "supplier_note_conflict"
    default_message = "Supplier note conflicts with an existing record."


class SupplierNoteVisibilityDenied(SupplierPermissionDenied):
    code = "supplier_note_visibility_denied"
    default_message = "You do not have permission to access this supplier note."


class SupplierSettingDomainError(SupplierDomainError):
    code = "supplier_setting_domain_error"
    default_message = "Supplier setting domain error."


class SupplierSettingNotFoundError(SupplierSettingDomainError, ResourceNotFound):
    code = "supplier_setting_not_found"
    default_message = "Supplier setting not found."


class SupplierSettingConflictError(SupplierSettingDomainError, ConflictError):
    code = "supplier_setting_conflict"
    default_message = "Supplier setting conflicts with an existing record."


class SupplierQuotaDomainError(SupplierDomainError):
    code = "supplier_quota_domain_error"
    default_message = "Supplier quota domain error."


class SupplierQuotaNotFoundError(SupplierQuotaDomainError, ResourceNotFound):
    code = "supplier_quota_not_found"
    default_message = "Supplier quota not found."


class SupplierQuotaConflictError(SupplierQuotaDomainError, ConflictError):
    code = "supplier_quota_conflict"
    default_message = "Supplier quota conflicts with an existing record."


class SupplierImportError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_import_error"
    default_message = "Supplier import failed."


class SupplierExportError(SupplierDomainError, BusinessRuleViolation):
    code = "supplier_export_error"
    default_message = "Supplier export failed."