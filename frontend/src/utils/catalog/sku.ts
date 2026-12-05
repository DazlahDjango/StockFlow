// frontend/src/utils/catalog/sku.ts

import { CATALOG_SKU_MAX_LENGTH } from "./constants";

const SKU_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._-]*$/;

export function isValidSku(value: string | null | undefined): boolean {
    if (!value) return false;
    if (value.length > CATALOG_SKU_MAX_LENGTH) return false;
    return SKU_PATTERN.test(value);
}

export function normalizeSku(value: string | null | undefined): string {
    if (!value) return "";
    return value.trim();
}

export function displaySku(value: string | null | undefined, fallback = "—"): string {
    const normalized = normalizeSku(value);
    return normalized === "" ? fallback : normalized;
}

export function generateSkuFromName(name: string | null | undefined, suffix?: string, maxLength = CATALOG_SKU_MAX_LENGTH): string {
    if (!name) return "";
    const base = name
        .normalize("NFKD")
        .replace(/[\u0300-\u036f]/g, "")
        .toUpperCase()
        .replace(/[^A-Z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "")
        .slice(0, maxLength - (suffix ? suffix.length + 1 : 0));
    return suffix ? `${base}-${suffix}` : base;
}

export function skuMatchesQuery(sku: string | null | undefined, query: string | null | undefined): boolean {
    if (!sku || !query) return false;
    return normalizeSku(sku).toLowerCase().includes(normalizeSku(query).toLowerCase());
}