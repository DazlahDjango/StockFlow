// frontend/src/components/catalog/attributes/ProductAttributeDeleteDialog.tsx

import { useProductAttributes } from "@/hooks/catalog";
import { CatalogConfirmDialog } from "../common";
import type { ProductAttribute } from "@/types/catalog";

export interface ProductAttributeDeleteDialogProps {
    tenantSlug: string;
    attribute: ProductAttribute | null;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ProductAttributeDeleteDialog = ({ tenantSlug, attribute, isOpen, onClose, onSuccess }: ProductAttributeDeleteDialogProps) => {
    const { remove, deleting } = useProductAttributes(tenantSlug);

    const handleConfirm = async () => {
        if (!attribute) return;
        try {
            await remove(attribute.id);
            onSuccess();
            onClose();
        } catch (err) { }
    };

    return (
        <CatalogConfirmDialog
            isOpen={isOpen}
            title="Delete Attribute"
            description={`Are you sure you want to delete "${attribute?.name}"? This will remove it from all products.`}
            confirmLabel="Delete Attribute"
            isDestructive
            isLoading={deleting}
            onConfirm={handleConfirm}
            onCancel={onClose}
        />
    );
};

export default ProductAttributeDeleteDialog;