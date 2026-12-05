// frontend/src/components/catalog/categories/CategoryArchiveDialog.tsx

import { useCategories } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { Category } from "@/types/catalog";

export interface CategoryArchiveDialogProps {
    tenantSlug: string;
    category: Category | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const CategoryArchiveDialog = ({ tenantSlug, category, isOpen, onClose, onSuccess }: CategoryArchiveDialogProps) => {
    const { archive, actioning } = useCategories(tenantSlug);

    const handleConfirm = async () => {
        if (!category) return;
        try {
            await archive(category.id);
            onSuccess();
            onClose();
        } catch (err) {
            // Handled by middleware
        }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Archive Category"
            description={`Are you sure you want to archive "${category?.name}"? It will be hidden from active lists but can be restored later.`}
            confirmLabel="Archive Category"
            isDestructive={false}
            isLoading={actioning}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default CategoryArchiveDialog;