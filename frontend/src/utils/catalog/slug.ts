// frontend/src/utils/catalog/slug.ts

import { CATALOG_SLUG_MAX_LENGTH } from "./constants";

const SLUG_PATTERN = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

export function isValidSlug(value: string | null | undefined): boolean {
    if (!value) return false;
    if (value.length > CATALOG_SLUG_MAX_LENGTH) return false;
    return SLUG_PATTERN.test(value);
}

export function slugify(input: string | null | undefined, maxLength = CATALOG_SLUG_MAX_LENGTH): string {
    if (!input) return "";
    return input
        .normalize("NFKD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLowerCase()
        .trim()
        .replace(/[^a-z0-9\s-]/g, "")
        .replace(/\s+/g, "-")
        .replace(/-+/g, "-")
        .replace(/^-+|-+$/g, "")
        .slice(0, maxLength);
}

export function previewSlug(name: string | null | undefined, currentSlug?: string | null, maxLength = CATALOG_SLUG_MAX_LENGTH): string {
    if (currentSlug) return currentSlug;
    return slugify(name, maxLength);
}

export function isSlugAvailableLocally(candidate: string, existingSlugs: string[], currentSlug?: string | null): boolean {
    if (!candidate) return false;
    if (currentSlug && candidate === currentSlug) return true;
    return !existingSlugs.includes(candidate);
}