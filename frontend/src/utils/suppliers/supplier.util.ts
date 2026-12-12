// frontend/src/utils/suppliers/supplier.util.ts

import type { Supplier, SupplierFilters, SupplierListItem, SupplierRiskLevel, SupplierStatus, SupplierType, SupplierPaymentTerm } from "../../types/suppliers";

export const SUPPLIER_STATUS_LABELS: Record<SupplierStatus, string> = {
    draft: "Draft",
    active: "Active",
    inactive: "Inactive",
    blocked: "Blocked",
    archived: "Archived",
};

export const SUPPLIER_TYPE_LABELS: Record<SupplierType, string> = {
    manufacturer: "Manufacturer",
    distributor: "Distributor",
    wholesaler: "Wholesaler",
    retailer: "Retailer",
    service_provider: "Service Provider",
    contractor: "Contractor",
    individual: "Individual",
    other: "Other",
};

export const SUPPLIER_PAYMENT_LABELS: Record<SupplierPaymentTerm, string> = {
    prepaid: "Prepaid",
    due_on_receipt: "Due on Receipt",
    net_7: "Net 7",
    net_15: "Net 15",
    net_30: "Net 30",
    net_45: "Net 45",
    net_60: "Net 60",
    net_90: "Net 90",
    custom: "Custom",
};

export const SUPPLIER_RISK_LABELS: Record<SupplierRiskLevel, string> = {
    low: "Low",
    medium: "Medium",
    high: "High",
    critical: "Critical",
};

export const SUPPLIER_PAYMENT_OPTIONS = Object.entries(SUPPLIER_PAYMENT_LABELS).map(([value, label]) => ({ value: value as SupplierPaymentTerm, label }));

export function supplierPaymentTermLabel(term: SupplierPaymentTerm): string {
    return SUPPLIER_PAYMENT_LABELS[term] ?? term;
}

export const SUPPLIER_STATUS_OPTIONS = Object.entries(SUPPLIER_STATUS_LABELS).map(([value, label]) => ({ value: value as SupplierStatus, label }));

export const SUPPLIER_TYPE_OPTIONS = Object.entries(SUPPLIER_TYPE_LABELS).map(([value, label]) => ({ value: value as SupplierType, label }));

export const SUPPLIER_RISK_OPTIONS = Object.entries(SUPPLIER_RISK_LABELS).map(([value, label]) => ({ value: value as SupplierRiskLevel, label }));

export function supplierStatusLabel(status: SupplierStatus): string {
    return SUPPLIER_STATUS_LABELS[status] ?? status;
}

export function supplierTypeLabel(type: SupplierType): string {
    return SUPPLIER_TYPE_LABELS[type] ?? type;
}

export function supplierRiskLabel(risk: SupplierRiskLevel): string {
    return SUPPLIER_RISK_LABELS[risk] ?? risk;
}

export function supplierDisplayName(supplier: Pick<Supplier, "name" | "legal_name"> | Pick<SupplierListItem, "name" | "legal_name">): string {
    return supplier.legal_name || supplier.name;
}

export function supplierFullDisplay(supplier: Pick<Supplier, "name" | "legal_name" | "code"> | Pick<SupplierListItem, "name" | "legal_name" | "code">): string {
    return `${supplier.code} · ${supplierDisplayName(supplier)}`;
}

export function supplierInitials(name: string): string {
    const parts = name.trim().split(/\s+/).filter(Boolean);
    if (parts.length === 0) return "?";
    const first = parts[0] ?? "";
    if (parts.length === 1) return first.slice(0, 2).toUpperCase();
    const second = parts[1] ?? "";
    return ((first[0] ?? "") + (second[0] ?? "")).toUpperCase();
}

export function supplierIsActive(supplier: Pick<Supplier, "status" | "is_deleted">): boolean {
    return supplier.status === "active" && !supplier.is_deleted;
}

export function supplierIsBlocked(supplier: Pick<Supplier, "status" | "is_blocked_for_procurement">): boolean {
    return supplier.status === "blocked" || supplier.is_blocked_for_procurement;
}

export function supplierIsPurchasable(supplier: Pick<Supplier, "status" | "is_blocked_for_procurement" | "is_deleted">): boolean {
    return supplier.status === "active" && !supplier.is_blocked_for_procurement && !supplier.is_deleted;
}

export function supplierIsArchived(supplier: Pick<Supplier, "status" | "is_deleted">): boolean {
    return supplier.status === "archived" || supplier.is_deleted;
}

export function supplierRiskRank(risk: SupplierRiskLevel): number {
    const order: Record<SupplierRiskLevel, number> = { low: 0, medium: 1, high: 2, critical: 3 };
    return order[risk] ?? 0;
}

export function supplierRiskColor(risk: SupplierRiskLevel): string {
    const map: Record<SupplierRiskLevel, string> = { low: "green", medium: "amber", high: "orange", critical: "red" };
    return map[risk] ?? "slate";
}

export function supplierStatusColor(status: SupplierStatus): string {
    const map: Record<SupplierStatus, string> = { draft: "slate", active: "green", inactive: "amber", blocked: "red", archived: "zinc" };
    return map[status] ?? "slate";
}

export function buildSupplierQueryParams(filters: SupplierFilters): Record<string, string | string[]> {
    const params: Record<string, string | string[]> = {};
    const candidateParams: Record<string, string | string[] | undefined> = {
        status: filters.status?.length ? filters.status : undefined,
        type: filters.type?.length ? filters.type : undefined,
        risk_level: filters.risk_level?.length ? filters.risk_level : undefined,
        payment_term: filters.payment_term?.length ? filters.payment_term : undefined,
        currency: filters.currency || undefined,
        country: filters.country || undefined,
        category_id: filters.category_id?.length ? filters.category_id.map(String) : undefined,
        tag: filters.tag?.length ? filters.tag : undefined,
        capability: filters.capability?.length ? filters.capability : undefined,
        is_preferred: filters.is_preferred !== undefined ? String(filters.is_preferred) : undefined,
        is_blocked_for_procurement: filters.is_blocked_for_procurement !== undefined ? String(filters.is_blocked_for_procurement) : undefined,
        is_deleted: filters.is_deleted !== undefined ? String(filters.is_deleted) : undefined,
        search: filters.search || undefined,
        sort_field: filters.sort_field || undefined,
        sort_direction: filters.sort_direction || undefined,
        page: filters.page !== undefined ? String(filters.page) : undefined,
        page_size: filters.page_size !== undefined ? String(filters.page_size) : undefined,
    };

    for (const [key, value] of Object.entries(candidateParams)) {
        if (value !== undefined) {
            params[key] = value;
        }
    }

    return params;
}

export function formatSupplierDateTime(value: string | null | undefined): string {
    if (!value) return "";
    try {
        return new Date(value).toLocaleString();
    } catch {
        return value;
    }
}

export function formatSupplierDate(value: string | null | undefined): string {
    if (!value) return "";
    try {
        return new Date(value).toLocaleDateString();
    } catch {
        return value;
    }
}