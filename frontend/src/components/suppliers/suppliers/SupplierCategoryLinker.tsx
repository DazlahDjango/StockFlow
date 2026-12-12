// frontend/src/components/suppliers/suppliers/SupplierCategoryLinker.tsx

import type { SupplierCategoryTreeNode } from "@/types/suppliers";
import { flattenCategoryTree } from "@/utils/suppliers";

interface SupplierCategoryLinkerProps {
    allCategories: SupplierCategoryTreeNode[];
    linkedIds: number[];
    onLink: (ids: number[]) => void;
    onUnlink: (ids: number[]) => void;
    isUpdating?: boolean;
}

const SupplierCategoryLinker = ({ allCategories, linkedIds, onLink, onUnlink, isUpdating }: SupplierCategoryLinkerProps) => {
    const flatCategories = flattenCategoryTree(allCategories);

    return (
        <div className="sup-category-linker">
            <ul className="sup-list-group">
                {flatCategories.map(({ category, depth }) => {
                    const isLinked = linkedIds.includes(category.id);
                    return (
                        <li key={category.id} className="sup-list-item" style={{ paddingLeft: `${depth * 16 + 12}px` }}>
                            <input
                                type="checkbox"
                                checked={isLinked}
                                onChange={() => isLinked ? onUnlink([category.id]) : onLink([category.id])}
                                disabled={isUpdating}
                                className="sup-checkbox"
                            />
                            <span className="sup-ml-2">{category.name}</span>
                        </li>
                    );
                })}
            </ul>
        </div>
    );
};

export default SupplierCategoryLinker;