// frontend/src/utils/catalog/permissions.ts

import type { ApiErrorDetail } from "@/types/catalog";

export interface CatalogActor {
    userId: string;
    tenantId: string;
    permissions: string[];
    policies: string[];
    isAdmin: boolean;
}

const POLICY_PREFIX = "catalog.";

export function isCatalogPolicy(policy: string): boolean {
    return policy.startsWith(POLICY_PREFIX);
}

export function hasPolicy(actor: CatalogActor | null | undefined, policy: string): boolean {
    if (!actor) return false;
    if (actor.isAdmin) return true;
    if (!isCatalogPolicy(policy)) return false;
    return actor.policies.includes(policy) || actor.permissions.includes(policy);
}

export function hasAnyPolicy(actor: CatalogActor | null | undefined, policies: string[]): boolean {
    if (!actor) return false;
    if (actor.isAdmin) return true;
    return policies.some((policy) => hasPolicy(actor, policy));
}

export function hasAllPolicies(actor: CatalogActor | null | undefined, policies: string[]): boolean {
    if (!actor) return false;
    if (actor.isAdmin) return true;
    return policies.every((policy) => hasPolicy(actor, policy));
}

export function canViewCatalog(actor: CatalogActor | null | undefined): boolean {
    return hasAnyPolicy(actor, ["catalog.product.view", "catalog.category.view", "catalog.unit_of_measure.view"]);
}

export function canManageProducts(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product.create") || hasPolicy(actor, "catalog.product.update") || hasPolicy(actor, "catalog.product.delete");
}

export function canManageCategories(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.category.create") || hasPolicy(actor, "catalog.category.update") || hasPolicy(actor, "catalog.category.delete");
}

export function canManageUnitsOfMeasure(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.unit_of_measure.create") || hasPolicy(actor, "catalog.unit_of_measure.update") || hasPolicy(actor, "catalog.unit_of_measure.delete");
}

export function canManageAttributes(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product_attribute.create") || hasPolicy(actor, "catalog.product_attribute.update") || hasPolicy(actor, "catalog.product_attribute.delete");
}

export function canManageVariants(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product_variant.create") || hasPolicy(actor, "catalog.product_variant.update") || hasPolicy(actor, "catalog.product_variant.delete");
}

export function canManageImages(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product_image.create") || hasPolicy(actor, "catalog.product_image.update") || hasPolicy(actor, "catalog.product_image.delete");
}

export function canPublishProducts(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product.publish");
}

export function canArchiveProducts(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product.archive");
}

export function canRestoreProducts(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.product.restore");
}

export function canExportCatalog(actor: CatalogActor | null | undefined): boolean {
    return hasPolicy(actor, "catalog.export");
}

export function isCatalogPolicyDeniedError(error: unknown): error is ApiErrorDetail {
    if (!error || typeof error !== "object") return false;
    const candidate = error as Partial<ApiErrorDetail>;
    if (typeof candidate.code !== "string") return false;
    return candidate.code === "catalog_permission_denied" || candidate.code === "catalog_tenant_mismatch" || candidate.code === "catalog_tenant_required";
}