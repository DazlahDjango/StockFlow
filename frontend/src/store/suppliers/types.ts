// frontend/src/store/suppliers/types.ts

import type { Supplier, SupplierListItem, SupplierContact, SupplierContactListItem, SupplierAddress, SupplierAddressListItem, SupplierDocument, SupplierDocumentListItem, SupplierCategory, SupplierCategoryListItem, SupplierCategoryTreeNode, SupplierBankAccount, SupplierBankAccountListItem, SupplierBankAccountSensitive, SupplierNote, SupplierNoteListItem, SupplierSetting, SupplierSettingDetailResponse, SupplierQuota, SupplierQuotaDetailResponse, SupplierQuotaSnapshotEntry, SupplierLookupItem, SupplierSummary } from "@/types/suppliers";

export interface AsyncState {
    loading: boolean;
    error: string | null;
    lastUpdated: number | null;
}

export interface SupplierState extends AsyncState {
    items: SupplierListItem[];
    detail: Supplier | null;
    summary: SupplierSummary | null;
    filters: Record<string, unknown>;
    pagination: {
        count: number;
        page: number;
        pageSize: number;
        pages: number;
    };
}

export interface ContactState extends AsyncState {
    items: SupplierContactListItem[];
    detail: SupplierContact | null;
}

export interface AddressState extends AsyncState {
    items: SupplierAddressListItem[];
    detail: SupplierAddress | null;
}

export interface DocumentState extends AsyncState {
    items: SupplierDocumentListItem[];
    detail: SupplierDocument | null;
}

export interface CategoryState extends AsyncState {
    items: SupplierCategoryListItem[];
    tree: SupplierCategoryTreeNode[];
    detail: SupplierCategory | null;
}

export interface BankAccountState extends AsyncState {
    items: SupplierBankAccountListItem[];
    detail: SupplierBankAccount | null;
    sensitive: SupplierBankAccountSensitive | null;
}

export interface NoteState extends AsyncState {
    items: SupplierNoteListItem[];
    detail: SupplierNote | null;
}

export interface SettingState extends AsyncState {
    items: SupplierSetting[];
    detail: SupplierSettingDetailResponse | null;
}

export interface QuotaState extends AsyncState {
    items: SupplierQuota[];
    snapshot: SupplierQuotaSnapshotEntry[];
    detail: SupplierQuotaDetailResponse | null;
}

export interface LookupState extends AsyncState {
    items: SupplierLookupItem[];
    searchResults: SupplierLookupItem[];
    cachedSummaries: Record<number, SupplierSummary>;
}

export interface SuppliersState {
    suppliers: SupplierState;
    contacts: ContactState;
    addresses: AddressState;
    documents: DocumentState;
    categories: CategoryState;
    bankAccounts: BankAccountState;
    notes: NoteState;
    settings: SettingState;
    quotas: QuotaState;
    lookup: LookupState;
}