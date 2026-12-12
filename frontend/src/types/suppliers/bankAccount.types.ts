// frontend/src/types/suppliers/bankAccount.types.ts

export type SupplierBankAccountType = "bank" | "mobile_money" | "wallet" | "other";

export interface SupplierBankAccount {
    id: number;
    tenant_id: string;
    supplier_id: number;
    account_type: SupplierBankAccountType;
    account_name: string;
    account_holder: string;
    account_number: string;
    masked_number: string;
    bank_name: string;
    branch: string;
    swift: string;
    iban: string;
    masked_iban: string;
    routing: string;
    currency: string;
    is_primary: boolean;
    is_verified: boolean;
    verified_at: string | null;
    verified_by_id: string | null;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierBankAccountListItem {
    id: number;
    tenant_id: string;
    supplier_id: number;
    account_type: SupplierBankAccountType;
    account_name: string;
    account_holder: string;
    masked_number: string;
    bank_name: string;
    currency: string;
    is_primary: boolean;
    is_verified: boolean;
    created_at: string;
    updated_at: string;
}

export interface SupplierBankAccountSensitive {
    id: number;
    supplier_id: number;
    account_number: string;
    iban: string;
    swift: string;
    routing: string;
    is_verified: boolean;
    verified_at: string | null;
}

export interface SupplierBankAccountCreatePayload {
    account_type?: SupplierBankAccountType;
    account_name: string;
    account_holder: string;
    account_number: string;
    bank_name?: string;
    branch?: string;
    swift?: string;
    iban?: string;
    routing?: string;
    currency: string;
    is_primary?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SupplierBankAccountUpdatePayload extends Partial<SupplierBankAccountCreatePayload> { }