// frontend/src/components/catalog/categories/CategoryDeleteDialog.tsx

import { useCategories } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Category } from "@/types/catalog";

export interface CategoryDeleteDialogProps {
    tenantSlug: string;
    category: Category | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const CategoryDeleteDialog = ({ tenantSlug, category, isOpen, onClose, onSuccess }: CategoryDeleteDialogProps) => {
    const { remove, deleting } = useCategories(tenantSlug);

    const handleConfirm = async () => {
        if (!category) return;
        try {
            await remove(category.id);
            onSuccess();
            onClose();
        } catch (err) {
            // Handled by middleware, dialog stays open
        }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Category"
            description={`Are you sure you want to delete "${category?.name}"? This action cannot be undone if it has no children or products.`}
            confirmLabel="Delete Category"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default CategoryDeleteDialog;