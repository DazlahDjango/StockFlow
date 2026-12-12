// frontend/src/components/suppliers/categories/CategoryDeleteDialog.tsx

import type { SupplierCategory } from "@/types/suppliers";
import { SupplierConfirmDialog } from "../common";

interface CategoryDeleteDialogProps {
    category: SupplierCategory | null;
    isOpen: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isLoading?: boolean;
}

const CategoryDeleteDialog = ({ category, isOpen, onClose, onConfirm, isLoading }: CategoryDeleteDialogProps) => {
    if (!category) return null;

    return (
        <SupplierConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={onConfirm}
            title="Delete Category"
            description={`Are you sure you want to delete "${category.name}"? This action cannot be undone.`}
            confirmLabel="Delete"
            isDestructive={true}
            isLoading={isLoading}
        />
    );
};

export default CategoryDeleteDialog;