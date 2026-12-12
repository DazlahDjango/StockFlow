// frontend/src/utils/suppliers/document.util.ts

import type { SupplierDocument, SupplierDocumentStatus, SupplierDocumentType } from "../../types/suppliers";

export const SUPPLIER_DOCUMENT_TYPE_LABELS: Record<SupplierDocumentType, string> = {
    contract: "Contract",
    tax_certificate: "Tax Certificate",
    registration: "Registration",
    insurance: "Insurance",
    compliance: "Compliance",
    bank_letter: "Bank Letter",
    price_list: "Price List",
    other: "Other",
};

export const SUPPLIER_DOCUMENT_STATUS_LABELS: Record<SupplierDocumentStatus, string> = {
    pending: "Pending",
    approved: "Approved",
    rejected: "Rejected",
    expired: "Expired",
};

export const SUPPLIER_DOCUMENT_TYPE_OPTIONS = Object.entries(SUPPLIER_DOCUMENT_TYPE_LABELS).map(([value, label]) => ({ value: value as SupplierDocumentType, label }));

export const SUPPLIER_DOCUMENT_STATUS_OPTIONS = Object.entries(SUPPLIER_DOCUMENT_STATUS_LABELS).map(([value, label]) => ({ value: value as SupplierDocumentStatus, label }));

export function supplierDocumentTypeLabel(type: SupplierDocumentType): string {
    return SUPPLIER_DOCUMENT_TYPE_LABELS[type] ?? type;
}

export function supplierDocumentStatusLabel(status: SupplierDocumentStatus): string {
    return SUPPLIER_DOCUMENT_STATUS_LABELS[status] ?? status;
}

export function supplierDocumentStatusColor(status: SupplierDocumentStatus): string {
    const map: Record<SupplierDocumentStatus, string> = { pending: "amber", approved: "green", rejected: "red", expired: "zinc" };
    return map[status] ?? "slate";
}

export function isDocumentExpired(document: Pick<SupplierDocument, "expires_at">): boolean {
    if (!document.expires_at) return false;
    const expiry = new Date(document.expires_at);
    if (Number.isNaN(expiry.getTime())) return false;
    return expiry.getTime() < Date.now();
}

export function documentDaysUntilExpiry(document: Pick<SupplierDocument, "expires_at">): number | null {
    if (!document.expires_at) return null;
    const expiry = new Date(document.expires_at);
    if (Number.isNaN(expiry.getTime())) return null;
    const diff = expiry.getTime() - Date.now();
    return Math.ceil(diff / (1000 * 60 * 60 * 24));
}

export function documentIsExpiringSoon(document: Pick<SupplierDocument, "expires_at">, thresholdDays = 30): boolean {
    const days = documentDaysUntilExpiry(document);
    if (days === null) return false;
    return days >= 0 && days <= thresholdDays;
}

export function formatFileSize(bytes: number): string {
    if (!Number.isFinite(bytes) || bytes <= 0) return "0 B";
    const units = ["B", "KB", "MB", "GB", "TB"];
    const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
    const value = bytes / Math.pow(1024, index);
    const unit = units[index] ?? "B";
    return `${value.toFixed(value >= 10 || index === 0 ? 0 : 1)} ${unit}`;
}

export function documentExtension(fileName: string): string {
    const parts = fileName.split(".");
    if (parts.length < 2) return "";
    return (parts[parts.length - 1] ?? "").toLowerCase();
}

export function documentIsPreviewable(mimeType: string): boolean {
    return mimeType.startsWith("image/") || mimeType === "application/pdf" || mimeType.startsWith("text/");
}

export function documentVersionLabel(version: number): string {
    return `v${version}`;
}