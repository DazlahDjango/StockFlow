// frontend/src/types/suppliers/setting.types.ts

export type SupplierSettingKey =
    | "require_code"
    | "code_prefix"
    | "code_sequence_padding"
    | "auto_generate_code"
    | "require_tax_id"
    | "require_primary_contact"
    | "require_billing_address"
    | "require_approved_documents"
    | "require_bank_verification"
    | "allow_duplicate_names"
    | "allow_multiple_primary_contacts"
    | "allow_self_reactivation"
    | "default_payment_term"
    | "default_currency"
    | "default_risk_level"
    | "default_country"
    | "document_expiry_warning_days"
    | "document_max_size_mb"
    | "document_allowed_extensions"
    | "bank_account_requires_verification"
    | "blocked_suppliers_block_procurement"
    | "archive_retention_days"
    | "audit_retention_days"
    | "enable_supplier_portal"
    | "enable_risk_scoring"
    | "enable_performance_tracking";

export interface SupplierSetting {
    id: number;
    tenant_id: string;
    key: SupplierSettingKey;
    value: unknown;
    is_enabled: boolean;
    description: string;
    created_at: string;
    updated_at: string;
}

export interface SupplierSettingDetailResponse {
    key: SupplierSettingKey;
    value: unknown;
    is_default: boolean;
}

export interface SupplierSettingUpdatePayload {
    value: unknown;
    is_enabled?: boolean;
}

export interface SupplierSettingBulkUpdatePayload {
    entries: Array<{ key: SupplierSettingKey; value: unknown; is_enabled?: boolean }>;
}