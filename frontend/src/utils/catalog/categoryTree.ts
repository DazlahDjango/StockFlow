// frontend/src/utils/catalog/categoryTree.ts

import type { Category, CategoryTreeNode } from "@/types/catalog";

export function buildCategoryTree(categories: Category[]): CategoryTreeNode[] {
    const nodesById = new Map<string, CategoryTreeNode>();
    for (const category of categories) {
        nodesById.set(category.id, { ...category, children: [] });
    }
    const roots: CategoryTreeNode[] = [];
    for (const category of categories) {
        const node = nodesById.get(category.id);
        if (!node) continue;
        if (category.parent && nodesById.has(category.parent)) {
            const parent = nodesById.get(category.parent);
            if (parent) parent.children.push(node);
        } else {
            roots.push(node);
        }
    }
    sortCategoryTree(roots);
    return roots;
}

export function sortCategoryTree(nodes: CategoryTreeNode[]): void {
    nodes.sort((a, b) => {
        if (a.display_order !== b.display_order) return a.display_order - b.display_order;
        return a.name.localeCompare(b.name);
    });
    for (const node of nodes) {
        if (node.children.length > 0) sortCategoryTree(node.children);
    }
}

export function flattenCategoryTree(nodes: CategoryTreeNode[], depth = 0): Array<Category & { depth: number }> {
    const result: Array<Category & { depth: number }> = [];
    for (const node of nodes) {
        const { children, ...category } = node;
        result.push({ ...category, depth });
        if (children.length > 0) {
            result.push(...flattenCategoryTree(children, depth + 1));
        }
    }
    return result;
}

export function findCategoryNode(nodes: CategoryTreeNode[], id: string): CategoryTreeNode | null {
    for (const node of nodes) {
        if (node.id === id) return node;
        if (node.children.length > 0) {
            const found = findCategoryNode(node.children, id);
            if (found) return found;
        }
    }
    return null;
}

export function findCategoryPath(nodes: CategoryTreeNode[], id: string, path: CategoryTreeNode[] = []): CategoryTreeNode[] | null {
    for (const node of nodes) {
        const nextPath = [...path, node];
        if (node.id === id) return nextPath;
        if (node.children.length > 0) {
            const found = findCategoryPath(node.children, id, nextPath);
            if (found) return found;
        }
    }
    return null;
}

export function collectCategoryDescendantIds(nodes: CategoryTreeNode[], id: string): string[] {
    const node = findCategoryNode(nodes, id);
    if (!node) return [];
    const ids: string[] = [];
    const walk = (current: CategoryTreeNode) => {
        for (const child of current.children) {
            ids.push(child.id);
            walk(child);
        }
    };
    walk(node);
    return ids;
}

export function isCategoryDescendantOf(nodes: CategoryTreeNode[], descendantId: string, ancestorId: string): boolean {
    const path = findCategoryPath(nodes, descendantId);
    if (!path) return false;
    return path.some((node) => node.id === ancestorId && node.id !== descendantId);
}

export function filterCategoryTree(nodes: CategoryTreeNode[], predicate: (category: CategoryTreeNode) => boolean): CategoryTreeNode[] {
    const result: CategoryTreeNode[] = [];
    for (const node of nodes) {
        const filteredChildren = filterCategoryTree(node.children, predicate);
        if (predicate(node) || filteredChildren.length > 0) {
            result.push({ ...node, children: filteredChildren });
        }
    }
    return result;
}