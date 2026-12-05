// frontend/src/hooks/catalog/useCategoryTree.ts

import { useMemo } from "react";
import { useAppSelector } from "@/store/hooks";
import { selectCategories } from "@/store/catalog";
import { buildCategoryTree, findCategoryNode, findCategoryPath, collectCategoryDescendantIds } from "@/utils/catalog";

export const useCategoryTree = () => {
    const categories = useAppSelector(selectCategories);

    return useMemo(() => {
        const tree = buildCategoryTree(categories);
        return {
            tree,
            getNode: (id: string) => findCategoryNode(tree, id),
            getPath: (id: string) => findCategoryPath(tree, id),
            getDescendants: (id: string) => collectCategoryDescendantIds(tree, id),
        };
    }, [categories]);
};