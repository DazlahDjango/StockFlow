// frontend/src/utils/suppliers/category.util.ts

import type { SupplierCategory, SupplierCategoryTreeNode } from "../../types/suppliers";

export function buildCategoryTree(categories: SupplierCategory[]): SupplierCategoryTreeNode[] {
    const byId = new Map<number, SupplierCategoryTreeNode>();
    categories.forEach((category) => byId.set(category.id, { category, children: [] }));
    const roots: SupplierCategoryTreeNode[] = [];
    categories.forEach((category) => {
        const node = byId.get(category.id);
        if (!node) return;
        if (category.parent_id !== null && byId.has(category.parent_id)) {
            byId.get(category.parent_id)!.children.push(node);
        } else {
            roots.push(node);
        }
    });
    return roots;
}

export function flattenCategoryTree(nodes: SupplierCategoryTreeNode[], depth = 0): Array<{ category: SupplierCategory; depth: number }> {
    const out: Array<{ category: SupplierCategory; depth: number }> = [];
    for (const node of nodes) {
        out.push({ category: node.category, depth });
        out.push(...flattenCategoryTree(node.children, depth + 1));
    }
    return out;
}

export function findCategoryAncestors(categories: SupplierCategory[], categoryId: number): SupplierCategory[] {
    const byId = new Map<number, SupplierCategory>();
    categories.forEach((c) => byId.set(c.id, c));
    const ancestors: SupplierCategory[] = [];
    let current = byId.get(categoryId);
    let depth = 0;
    while (current && current.parent_id !== null && depth < 64) {
        const parent = byId.get(current.parent_id);
        if (!parent) break;
        ancestors.unshift(parent);
        current = parent;
        depth += 1;
    }
    return ancestors;
}

export function categoryPathString(categories: SupplierCategory[], categoryId: number): string {
    const target = categories.find((c) => c.id === categoryId);
    if (!target) return "";
    const ancestors = findCategoryAncestors(categories, categoryId);
    return [...ancestors, target].map((c) => c.name).join(" / ");
}

export function isCategoryDescendant(categories: SupplierCategory[], candidateId: number, ancestorId: number): boolean {
    if (candidateId === ancestorId) return true;
    const ancestors = findCategoryAncestors(categories, candidateId);
    return ancestors.some((a) => a.id === ancestorId);
}

export function categorySlugFromName(name: string): string {
    return name
        .toLowerCase()
        .normalize("NFKD")
        .replace(/[^a-z0-9]+/g, "-")
        .replace(/^-+|-+$/g, "");
}