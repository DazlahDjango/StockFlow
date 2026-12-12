// frontend/src/components/suppliers/categories/CategoryParentPicker.tsx

import type { SupplierCategoryTreeNode } from "@/types/suppliers";
import { flattenCategoryTree } from "@/utils/suppliers";

interface CategoryParentPickerProps {
    tree: SupplierCategoryTreeNode[];
    selectedId: number | null;
    onChange: (id: number | null) => void;
    excludeId?: number;
}

const CategoryParentPicker = ({ tree, selectedId, onChange, excludeId }: CategoryParentPickerProps) => {
    const flat = flattenCategoryTree(tree);

    return (
        <select
            className="sup-input"
            value={selectedId || ""}
            onChange={(e) => onChange(e.target.value ? Number(e.target.value) : null)}
        >
            <option value="">-- No Parent (Root Level) --</option>
            {flat.map(({ category, depth }) => {
                if (excludeId && category.id === excludeId) return null;
                return (
                    <option key={category.id} value={category.id}>
                        {Array.from({ length: depth }).map(() => "— ").join("")}
                        {category.name}
                    </option>
                );
            })}
        </select>
    );
};

export default CategoryParentPicker;