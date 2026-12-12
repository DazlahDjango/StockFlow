// frontend/src/components/suppliers/categories/CategoryMoveDialog.tsx

import { useState } from "react";
import type { SupplierCategory, SupplierCategoryTreeNode, SupplierCategoryMovePayload } from "@/types/suppliers";
import CategoryParentPicker from "./CategoryParentPicker";
import { LuMoveRight, LuX } from "react-icons/lu";

interface CategoryMoveDialogProps {
    category: SupplierCategory | null;
    tree: SupplierCategoryTreeNode[];
    isOpen: boolean;
    onClose: () => void;
    onMove: (payload: SupplierCategoryMovePayload) => void;
    isMoving?: boolean;
}

const CategoryMoveDialog = ({ category, tree, isOpen, onClose, onMove, isMoving }: CategoryMoveDialogProps) => {
    const [parentId, setParentId] = useState<number | null>(category?.parent_id || null);

    if (!isOpen || !category) return null;

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onMove({ parent_id: parentId });
    };

    return (
        <div className="sup-dialog-overlay">
            <div className="sup-dialog">
                <h3 className="sup-dialog__title">Move Category</h3>
                <p className="sup-dialog__desc">Select a new parent for "{category.name}".</p>

                <form className="sup-form" onSubmit={handleSubmit}>
                    <div className="sup-form__group">
                        <label>New Parent Category</label>
                        <CategoryParentPicker
                            tree={tree}
                            selectedId={parentId}
                            excludeId={category.id}
                            onChange={setParentId}
                        />
                    </div>

                    <div className="sup-dialog__actions">
                        <button type="button" className="sup-btn sup-btn--secondary" onClick={onClose} disabled={isMoving}>
                            <LuX size={16} /> Cancel
                        </button>
                        <button type="submit" className="sup-btn sup-btn--primary" disabled={isMoving}>
                            <LuMoveRight size={16} /> {isMoving ? "Moving..." : "Move Category"}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default CategoryMoveDialog;